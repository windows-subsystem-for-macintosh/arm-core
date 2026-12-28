/* SPDX-License-Identifier: GPL-3.0-or-later
 * Darwin x86_64 stack probe: allocation length in RAX. Touch every
 * intervening page without moving the caller's stack or modifying RAX.
 */
.text
.globl wsm_stack_probe
.type wsm_stack_probe,@function
wsm_stack_probe:
    pushq %r10
    pushq %r11
    leaq 24(%rsp),%r10
    movq %rax,%r11
    testq %r11,%r11
    jz .Ldone
.Lpage:
    cmpq $4096,%r11
    jbe .Llast
    subq $4096,%r10
    testb $0,(%r10)
    subq $4096,%r11
    jmp .Lpage
.Llast:
    subq %r11,%r10
    testb $0,(%r10)
.Ldone:
    popq %r11
    popq %r10
    ret
.size wsm_stack_probe,.-wsm_stack_probe
.section .note.GNU-stack,"",@progbits
