"""AutoMask: four motor screen masking on an ESP32 with TMC2209 drivers."""
import gzip
from pathlib import Path

import esphome.codegen as cg
from esphome import automation
from esphome.components import uart, web_server_base
from esphome.components.esp32 import add_idf_sdkconfig_option, include_builtin_idf_component
from esphome.components.web_server_base import CONF_WEB_SERVER_BASE_ID
import esphome.config_validation as cv
from esphome.const import CONF_ID, CONF_RAW_DATA_ID

DEPENDENCIES = ["esp32", "uart", "network"]
AUTO_LOAD = ["web_server_base"]

ns = cg.esphome_ns.namespace("automask_component")
AutoMask = ns.class_("AutoMask", cg.Component, uart.UARTDevice)

CORNERS = ("bottom_left", "bottom_right", "top_left", "top_right")
OUT_PIN = cv.int_range(min=0, max=33)
IN_PIN = cv.int_range(min=0, max=39)

CORNER_SCHEMA = cv.Schema(
    {
        cv.Required("step_pin"): OUT_PIN,
        cv.Required("dir_pin"): OUT_PIN,
        cv.Optional("inverted", default=False): cv.boolean,
        cv.Required("sensor_pin"): IN_PIN,
        cv.Required("address"): cv.int_range(min=0, max=3),
        cv.Required("run_current"): cv.All(cv.current, cv.Range(min=0.1, max=1.7)),
        cv.Required("hold_current"): cv.All(cv.current, cv.Range(min=0.1, max=1.2)),
    }
)


def _different(config):
    pins = [config["enable_pin"]] + [config[c][k] for c in CORNERS for k in ("step_pin", "dir_pin", "sensor_pin")]
    if len(set(pins)) != len(pins):
        raise cv.Invalid("Two signals share a GPIO")
    if len({config[c]["address"] for c in CORNERS}) != 4:
        raise cv.Invalid("Every driver needs its own address")
    return config


CONFIG_SCHEMA = cv.All(
    cv.Schema(
        {
            cv.GenerateID(): cv.declare_id(AutoMask),
            cv.GenerateID(CONF_WEB_SERVER_BASE_ID): cv.use_id(web_server_base.WebServerBase),
            cv.GenerateID(CONF_RAW_DATA_ID): cv.declare_id(cg.uint8),
            cv.GenerateID("test_picture_id"): cv.declare_id(cg.uint8),
            cv.Required("screen_diagonal"): cv.float_range(min=25, max=200),  # inches, 16:9. The small test version is 28.9
            cv.Optional("park_gap", default=7.0): cv.float_range(min=0, max=20),
            cv.Optional("max_travel", default=290): cv.float_range(min=50, max=290),
            cv.Optional("motors_off_after", default=10): cv.float_range(min=0, max=1440),  # minutes at 16:9, 0 = never
            cv.Required("enable_pin"): OUT_PIN,
            cv.Optional("sense_resistor", default=0.11): cv.float_range(min=0.05, max=0.3),
            **{cv.Required(c): CORNER_SCHEMA for c in CORNERS},
            cv.Optional("on_change"): automation.validate_automation(single=True),
            cv.Optional("on_lines_saved"): automation.validate_automation(single=True),
        }
    )
    .extend(cv.COMPONENT_SCHEMA)
    .extend(uart.UART_DEVICE_SCHEMA),
    _different,
)


async def to_code(config):
    include_builtin_idf_component("esp_driver_gptimer")
    # The step timer has to keep running while settings are written to flash
    add_idf_sdkconfig_option("CONFIG_GPTIMER_ISR_CACHE_SAFE", True)
    add_idf_sdkconfig_option("CONFIG_GPTIMER_CTRL_FUNC_IN_IRAM", True)

    var = cg.new_Pvariable(config[CONF_ID])
    await cg.register_component(var, config)
    await uart.register_uart_device(var, config)
    cg.add(var.set_web_base(await cg.get_variable(config[CONF_WEB_SERVER_BASE_ID])))

    web = Path(__file__).parent / "web"
    page = gzip.compress((web / "index.html").read_bytes(), 9, mtime=0)
    cg.add(var.set_page(cg.progmem_array(config[CONF_RAW_DATA_ID], list(page)), len(page)))

    picture = (web / "test.png").read_bytes()
    cg.add(var.set_test_picture(cg.progmem_array(config["test_picture_id"], list(picture)), len(picture)))

    # Width with the same factor as the CAD model (params.py)
    cg.add(var.set_screen(config["screen_diagonal"] * 25.4 * 0.8716, config["park_gap"]))
    cg.add(var.set_limits(config["max_travel"], config["motors_off_after"]))
    cg.add(var.set_enable_pin(config["enable_pin"]))
    cg.add(var.set_rsense(config["sense_resistor"]))
    for i, name in enumerate(CORNERS):
        c = config[name]
        cg.add(var.set_corner(i, c["step_pin"], c["dir_pin"], c["inverted"], c["sensor_pin"], c["address"],
                              c["run_current"], c["hold_current"]))
    if "on_change" in config:
        await automation.build_automation(var.on_change(), [], config["on_change"])
    if "on_lines_saved" in config:
        await automation.build_automation(var.on_lines_saved(), [], config["on_lines_saved"])
