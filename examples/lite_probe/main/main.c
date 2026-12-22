#include "driver/gpio.h"
#include "driver/i2c_master.h"
#include "esp_log.h"
#include "freertos/FreeRTOS.h"
#include "freertos/task.h"

static const char *TAG = "lite";

static void probe(int port, gpio_num_t sda, gpio_num_t scl, uint8_t addr, const char *name)
{
    i2c_master_bus_config_t cfg = {
        .i2c_port = port, .sda_io_num = sda, .scl_io_num = scl,
        .clk_source = I2C_CLK_SRC_DEFAULT, .glitch_ignore_cnt = 7,
        .flags.enable_internal_pullup = true,
    };
    i2c_master_bus_handle_t bus;
    esp_err_t err = i2c_new_master_bus(&cfg, &bus);
    if (err != ESP_OK) {
        ESP_LOGE(TAG, "%s bus: %s", name, esp_err_to_name(err));
        return;
    }
    err = i2c_master_probe(bus, addr, 100);
    ESP_LOGI(TAG, "%s 0x%02x: %s", name, addr, esp_err_to_name(err));
    ESP_ERROR_CHECK(i2c_del_master_bus(bus));
}

void app_main(void)
{
    // Keep the E6 auxiliary supply off. Do not send panel commands.
    ESP_ERROR_CHECK(gpio_set_level(GPIO_NUM_2, 1));
    ESP_ERROR_CHECK(gpio_set_direction(GPIO_NUM_2, GPIO_MODE_OUTPUT));
    gpio_config_t power = {.pin_bit_mask = 1ULL << GPIO_NUM_0, .mode = GPIO_MODE_INPUT};
    gpio_config_t boot = {.pin_bit_mask = 1ULL << GPIO_NUM_9, .mode = GPIO_MODE_INPUT,
                          .pull_up_en = GPIO_PULLUP_ENABLE};
    ESP_ERROR_CHECK(gpio_config(&power));
    ESP_ERROR_CHECK(gpio_config(&boot));
    probe(0, GPIO_NUM_4, GPIO_NUM_5, 0x62, "MSA321");
    probe(1, GPIO_NUM_25, GPIO_NUM_22, 0x49, "AW32001E");
    int last = -1;
    for (;;) {
        int state = gpio_get_level(GPIO_NUM_0) * 2 + !gpio_get_level(GPIO_NUM_9);
        if (last != state) {
            ESP_LOGI(TAG, "POWER=%d BOOT=%d", state >> 1, state & 1);
            last = state;
        }
        vTaskDelay(pdMS_TO_TICKS(30));
    }
}
