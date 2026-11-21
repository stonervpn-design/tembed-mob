/**
 * target_input.c — M5Stack StickS3 two-button input driver
 *
 * The StickS3 has only two physical buttons (KEY1=GPIO11, KEY2=GPIO12), so a full
 * 6-key Flipper nav is mapped onto them for Phase 0:
 *
 *   KEY1 (GPIO11): InputKeyDown — tap = one step, HOLD = repeat (fast menu scroll).
 *   KEY2 (GPIO12): tap  = InputKeyOk   (select)
 *                  hold = InputKeyBack (fires at the long-press threshold)
 *
 * Up / Left / Right are not reachable from two buttons; they arrive in Phase 1 via
 * BMI270 tilt. Menus still work fully: scroll Down (wraps), Ok to select, hold Back.
 *
 * Buttons are wired to GND and read with the internal pull-up: pressed == level 0.
 */

#include "target_input.h"

#include <furi.h>
#include <input.h>
#include <driver/gpio.h>
#include "boards/board.h"

#define TAG "InputStickS3"

#define BTN_KEY1_GPIO ((gpio_num_t)BOARD_PIN_BTN_KEY1)
#define BTN_KEY2_GPIO ((gpio_num_t)BOARD_PIN_BTN_KEY2)

#define INPUT_LONG_PRESS_MS 500U
#define INPUT_REPEAT_MS     150U
#define KEY_DEBOUNCE_MS     30U

static void publish(FuriPubSub* pubsub, InputKey key, InputType type, uint32_t* seq) {
    InputEvent event = {
        .sequence_source = INPUT_SEQUENCE_SOURCE_KEYBOARD,
        .sequence_counter = ++(*seq),
        .key = key,
        .type = type,
    };
    furi_pubsub_publish(pubsub, &event);
}

/* Emit a complete synthetic tap (Press -> Short -> Release) for a resolved key. */
static void publish_tap(FuriPubSub* pubsub, InputKey key, uint32_t* seq) {
    publish(pubsub, key, InputTypePress, seq);
    publish(pubsub, key, InputTypeShort, seq);
    publish(pubsub, key, InputTypeRelease, seq);
}

typedef struct {
    bool pressed; /* debounced logical state */
    bool raw_last; /* last raw sample */
    uint32_t changed_at; /* tick of last raw change (debounce) */
    uint32_t press_started_at;
    bool long_fired; /* KEY2: Back already fired this hold */
    bool repeating; /* KEY1: past long threshold, repeating */
    uint32_t last_repeat_at;
} BtnState;

static BtnState s_key1;
static BtnState s_key2;

static bool s_ready = false;

void target_input_init(void) {
    gpio_config_t cfg = {
        .pin_bit_mask = (1ULL << BOARD_PIN_BTN_KEY1) | (1ULL << BOARD_PIN_BTN_KEY2),
        .mode = GPIO_MODE_INPUT,
        .pull_up_en = GPIO_PULLUP_ENABLE,
        .pull_down_en = GPIO_PULLDOWN_DISABLE,
        .intr_type = GPIO_INTR_DISABLE,
    };
    gpio_config(&cfg);

    s_key1 = (BtnState){0};
    s_key2 = (BtnState){0};
    s_key1.raw_last = false;
    s_key2.raw_last = false;
    s_ready = true;
    FURI_LOG_I(TAG, "StickS3 2-button input init (KEY1=GPIO%d KEY2=GPIO%d)",
               (int)BOARD_PIN_BTN_KEY1, (int)BOARD_PIN_BTN_KEY2);
}

/* Debounce a raw sample into btn->pressed; returns true if the debounced state
 * just transitioned, with *now_pressed set to the new state. */
static bool debounce(BtnState* btn, bool raw_now, uint32_t now, bool* now_pressed) {
    if(raw_now != btn->raw_last) {
        btn->raw_last = raw_now;
        btn->changed_at = now;
        return false;
    }
    if(raw_now != btn->pressed &&
       (now - btn->changed_at) >= furi_ms_to_ticks(KEY_DEBOUNCE_MS)) {
        btn->pressed = raw_now;
        *now_pressed = raw_now;
        return true;
    }
    return false;
}

void target_input_poll(FuriPubSub* pubsub, uint32_t* sequence_counter) {
    if(!s_ready) return;
    const uint32_t now = furi_get_tick();
    const uint32_t long_ticks = furi_ms_to_ticks(INPUT_LONG_PRESS_MS);
    const uint32_t repeat_ticks = furi_ms_to_ticks(INPUT_REPEAT_MS);

    /* Active-low: pressed == level 0 */
    bool raw1 = (gpio_get_level(BTN_KEY1_GPIO) == 0);
    bool raw2 = (gpio_get_level(BTN_KEY2_GPIO) == 0);

    /* ---- KEY1 = Down (tap + hold-repeat) ---- */
    bool changed1, state1 = false;
    changed1 = debounce(&s_key1, raw1, now, &state1);
    if(changed1) {
        if(state1) {
            /* pressed */
            s_key1.press_started_at = now;
            s_key1.repeating = false;
            s_key1.last_repeat_at = now;
            publish(pubsub, InputKeyDown, InputTypePress, sequence_counter);
        } else {
            /* released */
            if(!s_key1.repeating) {
                /* short tap -> single Down step */
                publish(pubsub, InputKeyDown, InputTypeShort, sequence_counter);
            }
            publish(pubsub, InputKeyDown, InputTypeRelease, sequence_counter);
        }
    } else if(s_key1.pressed) {
        if(!s_key1.repeating && (now - s_key1.press_started_at) >= long_ticks) {
            s_key1.repeating = true;
            s_key1.last_repeat_at = now;
            publish(pubsub, InputKeyDown, InputTypeLong, sequence_counter);
        } else if(s_key1.repeating && (now - s_key1.last_repeat_at) >= repeat_ticks) {
            s_key1.last_repeat_at = now;
            publish(pubsub, InputKeyDown, InputTypeRepeat, sequence_counter);
        }
    }

    /* ---- KEY2 = Ok (tap) / Back (hold) ---- */
    bool changed2, state2 = false;
    changed2 = debounce(&s_key2, raw2, now, &state2);
    if(changed2) {
        if(state2) {
            s_key2.press_started_at = now;
            s_key2.long_fired = false;
        } else {
            if(!s_key2.long_fired) {
                /* quick tap -> Ok */
                publish_tap(pubsub, InputKeyOk, sequence_counter);
            }
        }
    } else if(s_key2.pressed && !s_key2.long_fired &&
              (now - s_key2.press_started_at) >= long_ticks) {
        /* held past threshold -> Back, immediately */
        s_key2.long_fired = true;
        publish_tap(pubsub, InputKeyBack, sequence_counter);
    }
}
