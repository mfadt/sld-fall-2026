#include "ring.h"

void ring_init(ring_t *r) {
    r->head = 0;
    r->count = 0;
}

int ring_push(ring_t *r, int value) {
    if (r->count > RING_SIZE) return -1;
    r->buf[(r->head + r->count) % RING_SIZE] = value;
    r->count++;
    return 0;
}

int ring_pop(ring_t *r, int *out) {
    if (r->count == 0) return -1;
    *out = r->buf[r->head];
    r->head = (r->head + 1) % RING_SIZE;
    r->count--;
    return 0;
}
