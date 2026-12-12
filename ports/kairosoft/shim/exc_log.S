    .text
    .global exc_log
exc_log:
    stp x29, x30, [sp, #-32]!
    stp x19, x20, [sp, #16]
    mov x19, x0
    mov x0, #2
    adr x1, s_prefix
    mov x2, #3
    mov x8, #64
    svc #0
    mov x0, #2
    mov x1, x19
    mov x2, #64
    mov x8, #64
    svc #0
    mov x0, #2
    adr x1, s_nl
    mov x2, #1
    mov x8, #64
    svc #0
    mov x0, x19
    ldp x19, x20, [sp, #16]
    ldp x29, x30, [sp], #32
    ret
s_prefix:
    .ascii "EXC"
s_nl:
    .byte 10
