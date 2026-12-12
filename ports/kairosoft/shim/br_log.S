    .text
    .global brlog
brlog:
    stp x29, x30, [sp, #-48]!
    stp x0, x1, [sp, #16]
    mov x0, #2
    adr x1, tag
    mov x2, #2
    mov x8, #64
    svc #0
    ldr x9, [sp, #16]
    add x1, x9, #192
    mov x0, #2
    mov x2, #24
    mov x8, #64
    svc #0
    mov x0, #2
    adr x1, tag2
    mov x2, #2
    mov x8, #64
    svc #0
    ldr x9, [sp, #16]
    add x1, x9, #272
    mov x0, #2
    mov x2, #4
    mov x8, #64
    svc #0
    mov x0, #2
    adr x1, nl
    mov x2, #1
    mov x8, #64
    svc #0
    ldp x0, x1, [sp, #16]
    ldp x29, x30, [sp], #48
    stp x22, x21, [sp, #-48]!
    b 0
tag:
    .ascii "BR"
tag2:
    .ascii "ST"
nl:
    .byte 10
