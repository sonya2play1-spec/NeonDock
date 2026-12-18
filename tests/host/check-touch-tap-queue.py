#!/usr/bin/env python3
"""Check the real C/ObjC tap enqueue function without UIKit or Wine."""
from pathlib import Path
import os
import subprocess
import tempfile

root = Path(__file__).resolve().parents[2]
src = (root / "app/Madeira/Winios/Winios.m").read_text()
fn = src[src.index("int winios_post_touch_tap("):src.index("void winios_post_touch_move(")]
glue = r'''
#include <stdio.h>
#include <pthread.h>
#include <assert.h>
#include <string.h>
#define WINIOS_RING_SIZE 8u
#define WINIOS_EV_MOUSE 1u
#define MOUSEEVENTF_MOVE 1u
#define MOUSEEVENTF_LEFTDOWN 2u
#define MOUSEEVENTF_LEFTUP 4u
#define MOUSEEVENTF_ABSOLUTE 0x8000u
typedef struct { unsigned type; int x,y; unsigned flags,data; } winios_input_event_t;
static struct {
    pthread_mutex_t lock; unsigned head,tail;
    winios_input_event_t buf[WINIOS_RING_SIZE];
} g_input_q = { .lock = PTHREAD_MUTEX_INITIALIZER };
static unsigned updates;
static void winios_game_cursor_touch(int x, int y) { (void)x; (void)y; ++updates; }
'''
checks = r'''
static void check(unsigned idx, int x, int y, unsigned flag) {
    winios_input_event_t e = g_input_q.buf[idx];
    assert(e.type == WINIOS_EV_MOUSE && e.x == x && e.y == y);
    assert(e.flags == (0x8000u | flag) && e.data == 0);
}
int main(void) {
    assert(winios_post_touch_tap(120, 55));
    assert(winios_post_touch_tap(480, 200));
    for (unsigned i = 0; i < 3; ++i) {
        check(i, 120, 55, 1u << i);
        check(i+3, 480, 200, 1u << i);
    }
    assert(g_input_q.head == 6 && updates == 2);
    winios_input_event_t saved[WINIOS_RING_SIZE];
    memcpy(saved, g_input_q.buf, sizeof(saved));
    assert(!winios_post_touch_tap(7, 9));
    assert(!memcmp(saved, g_input_q.buf, sizeof(saved)));
    assert(g_input_q.head == 6 && updates == 2);
    g_input_q.tail = 2;
    assert(winios_post_touch_tap(7, 9));
    check(6, 7, 9, 1); check(7, 7, 9, 2); check(0, 7, 9, 4);
    assert(g_input_q.head == 1 && g_input_q.tail == 2 && updates == 3);
    for (unsigned head = 0; head < WINIOS_RING_SIZE; ++head) {
        for (unsigned queued = 0; queued < WINIOS_RING_SIZE; ++queued) {
            g_input_q.head = head;
            g_input_q.tail = (head + WINIOS_RING_SIZE - queued) % WINIOS_RING_SIZE;
            unsigned tail = g_input_q.tail, before = updates;
            memset(g_input_q.buf, 0, sizeof(g_input_q.buf));
            int accept = queued <= WINIOS_RING_SIZE - 4;
            assert(winios_post_touch_tap(25, 55) == accept);
            assert(g_input_q.head == (head + 3u * (unsigned)accept) % WINIOS_RING_SIZE);
            assert(g_input_q.tail == tail && updates == before + (unsigned)accept);
            if (accept) {
                for (unsigned i = 0; i < 3; ++i)
                    check((head + i) % WINIOS_RING_SIZE, 25, 55, 1u << i);
            }
            for (unsigned i = 0; i < queued; ++i)
                assert(g_input_q.buf[(tail + i) % WINIOS_RING_SIZE].flags == 0);
        }
    }
}
'''
with tempfile.TemporaryDirectory() as d:
    p = Path(d) / "tap.c"
    p.write_text(glue + fn + checks)
    exe = Path(d) / "tap"
    subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall", "-Wextra", "-Werror",
                    "-pthread", str(p), "-o", str(exe)], check=True)
    subprocess.run([str(exe)], check=True, capture_output=True, text=True)
print("Tap queue: event order, distinct positions, and all 64 ring buffer positions/capacity cases passed.")
