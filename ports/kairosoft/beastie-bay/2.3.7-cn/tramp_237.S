/* libmain JNI_OnLoad trampoline for the 2.3.7 build (Unity 2022.3). */
    .text
    .global _tramp
_tramp:
    str x30, [sp, #-16]!
    sub sp, sp, #32
    stp x19, x20, [sp]
    stp x0, x1, [sp, #16]
    adr x0, str_path
    mov w1, #0x102
    bl dlopen_plt
    cbz x0, done
    mov x19, x0
    adr x1, str_sym
    mov x0, x19
    bl dlsym_plt
    cbz x0, done
    mov x19, x0
    ldp x0, x1, [sp, #16]
    blr x19
done:
    ldp x19, x20, [sp]
    ldp x0, x1, [sp, #16]
    add sp, sp, #32
    b orig_next
str_path:
    .asciz "/mnt/sdcard/App/Mujin237/arm64/lib/libkairo.so"
str_sym:
    .asciz "kairo_init"
