from app.services.calculo_frete_service import calcular_frete


def test_calculo_500km_3_eixos():
    resultado = calcular_frete(
        quilometragem=500,
        numero_eixos=3,
    )

    assert resultado["quilometragem"] == 500
    assert resultado["numero_eixos"] == 3
    assert resultado["coeficiente_km"] == 5.0977
    assert resultado["custo_deslocamento"] == 2548.85
    assert resultado["custo_carga_descarga"] == 541.86
    assert resultado["valor_total_frete"] == 3090.71