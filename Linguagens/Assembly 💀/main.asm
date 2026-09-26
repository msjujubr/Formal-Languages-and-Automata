section .data
    mensagem db "Hello, World!", 10
    tamanho equ $ - mensagem

section .text
    global _start

_start:
    ; write(1, mensagem, tamanho)
    mov rax, 1          ; syscall: write
    mov rdi, 1          ; stdout
    mov rsi, mensagem   ; endereço da mensagem
    mov rdx, tamanho    ; tamanho
    syscall

    ; exit(0)
    mov rax, 60         ; syscall: exit
    mov rdi, 0          ; código de saída
    syscall