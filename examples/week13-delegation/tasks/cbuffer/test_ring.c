#include <stdio.h>
#include <assert.h>
#include "ring.h"
int main(void) {
    ring_t r; ring_init(&r); int v;
    for (int i = 0; i < RING_SIZE; i++) assert(ring_push(&r, i) == 0);
    assert(ring_push(&r, 99) == -1);           /* must reject when full */
    assert(r.count == RING_SIZE);              /* and must not have grown */
    for (int i = 0; i < RING_SIZE; i++) { assert(ring_pop(&r, &v) == 0); assert(v == i); }
    assert(ring_pop(&r, &v) == -1);
    assert(ring_push(&r, 7) == 0 && ring_pop(&r, &v) == 0 && v == 7);
    printf("OK\n");
    return 0;
}
