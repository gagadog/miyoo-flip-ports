/* libmain JNI_OnLoad trampoline for the Unity 2021.3 Kairosoft build.
 * libmain.so is loaded at its vaddr; this blob lives at 0x4000.
 * dlopen_plt/dlsym_plt/orig_next come from --defsym.
 */
    .text
    .global _tramp
_tramp:
    str x30, [sp, #-16]!          /* the original first instruction */
    sub sp, sp, #32
    stp x19, x20, [sp]
    stp x0, x1, [sp, #16]         /* JavaVM*, reserved */
    adr x0, str_path
    mov w1, #0x102                /* RTLD_NOW | RTLD_GLOBAL */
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
    ldp x0, x1, [sp, #16]         /* the original JNI_OnLoad expects the JavaVM */
    add sp, sp, #32
    b orig_next
str_path:
    .asciz "/mnt/sdcard/App/Mujin/arm64/lib/libkairo.so"
str_sym:
    .asciz "kairo_init"
