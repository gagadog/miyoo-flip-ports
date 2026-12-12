    .text
    .global idxlog
idxlog:
    stp x29, x30, [sp, #-64]!
    stp x0, x1, [sp, #16]
    stp x2, x3, [sp, #32]
    str x4, [sp, #48]
    mov x4, x0
    mov x0, #2
    adr x1, tagP
    mov x2, #2
    mov x8, #64
    svc #0
    cbz x4, 1f
    ldr w5, [x4, #0x10]
    cmp w5, #60
    b.le 0f
    mov w5, #60
0:
    mov x0, #2
    add x1, x4, #0x14
    lsl x2, x5, #1
    mov x8, #64
    svc #0
1:
    mov x0, #2
    adr x1, nl
    mov x2, #1
    mov x8, #64
    svc #0
    ldr x4, [sp, #24]
    mov x0, #2
    adr x1, tagM
    mov x2, #2
    mov x8, #64
    svc #0
    cbz x4, 3f
    ldr w5, [x4, #0x10]
    cmp w5, #60
    b.le 2f
    mov w5, #60
2:
    mov x0, #2
    add x1, x4, #0x14
    lsl x2, x5, #1
    mov x8, #64
    svc #0
3:
    mov x0, #2
    adr x1, nl
    mov x2, #1
    mov x8, #64
    svc #0
    ldp x0, x1, [sp, #16]
    ldp x2, x3, [sp, #32]
    ldr x4, [sp, #48]
    ldp x29, x30, [sp], #64
    b 0
tagP:
    .ascii "P:"
tagM:
    .ascii "M:"
nl:
    .byte 10
