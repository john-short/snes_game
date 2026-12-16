// Minimal libretro frontend for the playtest bench (compiled with emscripten, statically linked to snes9x).
#include <stdint.h>
#include <stdbool.h>
#include <string.h>
#include <stdlib.h>
#include <emscripten.h>
#include "libretro.h"

static uint32_t fb[512 * 478];
static int fb_w = 256, fb_h = 224;
static int pixfmt = RETRO_PIXEL_FORMAT_0RGB1555;
static int16_t abuf[8192];
static int acount = 0;          // int16 values (2 per stereo frame)
static uint16_t pad = 0;
static uint8_t *rom = 0;

static bool env_cb(unsigned cmd, void *data) {
  switch (cmd) {
  case RETRO_ENVIRONMENT_SET_PIXEL_FORMAT: pixfmt = *(int *)data; return true;
  case RETRO_ENVIRONMENT_GET_CAN_DUPE: *(bool *)data = true; return true;
  case RETRO_ENVIRONMENT_GET_SYSTEM_DIRECTORY:
  case RETRO_ENVIRONMENT_GET_SAVE_DIRECTORY: *(const char **)data = "/tmp"; return true;
  case RETRO_ENVIRONMENT_GET_VARIABLE: {
    struct retro_variable *v = data;
    if (v->key && !strcmp(v->key, "snes9x_region")) { v->value = "ntsc"; return true; }
    return false; }
  case RETRO_ENVIRONMENT_GET_VARIABLE_UPDATE: *(bool *)data = false; return true;
  case RETRO_ENVIRONMENT_GET_INPUT_BITMASKS: return true;
  }
  return false;
}
static void video_cb(const void *data, unsigned w, unsigned h, size_t pitch) {
  if (!data) return;
  fb_w = w; fb_h = h;
  for (unsigned y = 0; y < h; y++) {
    const uint8_t *row = (const uint8_t *)data + y * pitch;
    uint32_t *o = fb + y * w;
    for (unsigned x = 0; x < w; x++) {
      uint32_t r, g, b;
      if (pixfmt == RETRO_PIXEL_FORMAT_XRGB8888) {
        uint32_t p = ((const uint32_t *)row)[x]; r = (p >> 16) & 255; g = (p >> 8) & 255; b = p & 255;
      } else if (pixfmt == RETRO_PIXEL_FORMAT_RGB565) {
        uint16_t p = ((const uint16_t *)row)[x]; r = (p >> 11) << 3; g = ((p >> 5) & 63) << 2; b = (p & 31) << 3;
        r |= r >> 5; g |= g >> 6; b |= b >> 5;
      } else {
        uint16_t p = ((const uint16_t *)row)[x]; r = ((p >> 10) & 31) << 3; g = ((p >> 5) & 31) << 3; b = (p & 31) << 3;
        r |= r >> 5; g |= g >> 5; b |= b >> 5;
      }
      o[x] = 0xFF000000u | (b << 16) | (g << 8) | r;   // RGBA bytes in memory
    }
  }
}
static void audio_cb(int16_t l, int16_t r) { if (acount < 8190) { abuf[acount++] = l; abuf[acount++] = r; } }
static size_t audio_batch_cb(const int16_t *d, size_t frames) {
  size_t n = frames * 2; if (acount + n > 8192) n = 8192 - acount;
  memcpy(abuf + acount, d, n * 2); acount += n; return frames;
}
static void poll_cb(void) {}
static int16_t input_cb(unsigned port, unsigned device, unsigned index, unsigned id) {
  if (port != 0 || device != RETRO_DEVICE_JOYPAD) return 0;
  if (id == RETRO_DEVICE_ID_JOYPAD_MASK) return pad;
  return (pad >> id) & 1;
}

EMSCRIPTEN_KEEPALIVE int s9_init(void) {
  retro_set_environment(env_cb); retro_set_video_refresh(video_cb);
  retro_set_audio_sample(audio_cb); retro_set_audio_sample_batch(audio_batch_cb);
  retro_set_input_poll(poll_cb); retro_set_input_state(input_cb);
  retro_init(); return 1;
}
EMSCRIPTEN_KEEPALIVE uint8_t *s9_alloc(int n) { return malloc(n); }
EMSCRIPTEN_KEEPALIVE int s9_load(uint8_t *data, int len) {
  rom = data;
  struct retro_game_info gi = { "game.sfc", data, (size_t)len, 0 };
  return retro_load_game(&gi);
}
EMSCRIPTEN_KEEPALIVE void s9_run(int mask) { pad = mask; acount = 0; retro_run(); }
EMSCRIPTEN_KEEPALIVE uint32_t *s9_fb(void) { return fb; }
EMSCRIPTEN_KEEPALIVE int s9_fb_w(void) { return fb_w; }
EMSCRIPTEN_KEEPALIVE int s9_fb_h(void) { return fb_h; }
EMSCRIPTEN_KEEPALIVE int16_t *s9_audio(void) { return abuf; }
EMSCRIPTEN_KEEPALIVE int s9_audio_n(void) { return acount; }
EMSCRIPTEN_KEEPALIVE int s9_ser_size(void) { return retro_serialize_size(); }
EMSCRIPTEN_KEEPALIVE int s9_save(uint8_t *out, int n) { return retro_serialize(out, n); }
EMSCRIPTEN_KEEPALIVE int s9_restore(uint8_t *in, int n) { return retro_unserialize(in, n); }
EMSCRIPTEN_KEEPALIVE uint8_t *s9_mem(int id) { return retro_get_memory_data(id); }
EMSCRIPTEN_KEEPALIVE int s9_mem_size(int id) { return retro_get_memory_size(id); }
EMSCRIPTEN_KEEPALIVE void s9_reset(void) { retro_reset(); }
EMSCRIPTEN_KEEPALIVE double s9_rate(void) { struct retro_system_av_info i; retro_get_system_av_info(&i); return i.timing.sample_rate; }
EMSCRIPTEN_KEEPALIVE double s9_fps(void) { struct retro_system_av_info i; retro_get_system_av_info(&i); return i.timing.fps; }
