#ifndef RING_H
#define RING_H
#define RING_SIZE 4
typedef struct { int buf[RING_SIZE]; int head; int count; } ring_t;
void ring_init(ring_t *r);
int ring_push(ring_t *r, int value);
int ring_pop(ring_t *r, int *out);
#endif
