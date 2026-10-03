import re


def normalizar_documento(documento: str) -> str:
    return re.sub(r"\D", "", documento)


def validar_tamanho_documento(documento: str, tipo_usuario: str) -> str:
    valor = normalizar_documento(documento)
    if tipo_usuario == "TUTOR" and len(valor) != 11:
        raise ValueError("Tutor deve informar um CPF válido.")
    if len(valor) not in (11, 14) or len(set(valor)) == 1:
        raise ValueError("Informe um CPF ou CNPJ válido.")
    if len(valor) == 11:
        for tamanho in (9, 10):
            soma = sum(
                int(digito) * peso
                for digito, peso in zip(valor[:tamanho], range(tamanho + 1, 1, -1))
            )
            verificador = (soma * 10 % 11) % 10
            if verificador != int(valor[tamanho]):
                raise ValueError("CPF inválido.")
    else:
        for tamanho, pesos in (
            (12, [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]),
            (13, [6, 5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]),
        ):
            resto = sum(int(d) * p for d, p in zip(valor[:tamanho], pesos)) % 11
            if (0 if resto < 2 else 11 - resto) != int(valor[tamanho]):
                raise ValueError("CNPJ inválido.")
    return valor
