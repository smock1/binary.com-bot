#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════
    TESTS PARA MARTINGALA DO TURBO

    Suite de pruebas para verificar funcionamiento correcto
═══════════════════════════════════════════════════════════════
"""

import sys
import os
import json
from pathlib import Path

# Importar las clases
from baccarat_mode3_martingala_do import (
    MartingalaDO_Turbo,
    Mode3ABCController_MartingalaDO
)


def test_inicializacion():
    """Test 1: Inicialización correcta"""
    print("\n" + "="*60)
    print("TEST 1: Inicialización")
    print("="*60)

    casino = MartingalaDO_Turbo(
        bankroll_inicial=28000,
        max_A=350,
        estado_file="test_estado.json"
    )

    # Verificar valores iniciales
    assert casino.A == 1, "A debe iniciar en 1"
    assert casino.bankroll == 28000, "Bankroll debe ser 28000"
    assert casino.suma_acumulada == 0, "suma_acumulada debe iniciar en 0"
    assert casino.intentos == 0, "intentos debe iniciar en 0"
    assert casino.streak_loss == 0, "streak_loss debe iniciar en 0"

    prog = casino.get_progression()
    assert prog == (1, 2, 4), f"Progresión debe ser (1,2,4), es {prog}"

    print("✅ Inicialización correcta")
    print(f"   A={casino.A}, bankroll={casino.bankroll:,}")
    print(f"   Progresión: {prog}")

    # Limpiar archivo de test
    if Path("test_estado.json").exists():
        Path("test_estado.json").unlink()

    return True


def test_win_i1():
    """Test 2: Win en primer intento"""
    print("\n" + "="*60)
    print("TEST 2: Win en i1")
    print("="*60)

    casino = MartingalaDO_Turbo(estado_file="test_estado2.json")

    # Valores iniciales
    bank_inicial = casino.bankroll
    A_inicial = casino.A

    # Win en i1
    casino.ganar(intento_ganador=0)

    # Verificar
    assert casino.wins_totales == 1, "Debe tener 1 win"
    assert casino.bankroll == bank_inicial + A_inicial, "Bankroll debe aumentar en A"
    assert casino.intentos == 0, "intentos debe resetear a 0"
    assert casino.streak_loss == 0, "streak_loss debe resetear a 0"

    print(f"✅ Win i1 correcto")
    print(f"   Bankroll: {bank_inicial:,} → {casino.bankroll:,} (+{A_inicial})")

    # Limpiar
    if Path("test_estado2.json").exists():
        Path("test_estado2.json").unlink()

    return True


def test_loss_completo():
    """Test 3: Loss completo (3 misses)"""
    print("\n" + "="*60)
    print("TEST 3: Loss completo")
    print("="*60)

    casino = MartingalaDO_Turbo(estado_file="test_estado3.json")

    # Valores iniciales
    bank_inicial = casino.bankroll
    A_inicial = casino.A

    # Perder 3 veces
    casino.perder()  # Miss i1
    assert casino.intentos == 1, "Debe estar en intento 1"

    casino.perder()  # Miss i2
    assert casino.intentos == 2, "Debe estar en intento 2"

    casino.perder()  # LOSS REAL
    assert casino.intentos == 0, "Debe resetear a 0 después de loss"

    # Verificar
    assert casino.loss_real_totales == 1, "Debe tener 1 loss real"
    assert casino.streak_loss == 1, "Debe tener streak_loss=1"
    assert casino.bankroll == bank_inicial - (A_inicial * 7), "Debe perder 7A"
    assert casino.A > A_inicial, "A debe aumentar después de loss"

    print(f"✅ Loss completo correcto")
    print(f"   Bankroll: {bank_inicial:,} → {casino.bankroll:,} (-{A_inicial * 7})")
    print(f"   A: {A_inicial} → {casino.A}")

    # Limpiar
    if Path("test_estado3.json").exists():
        Path("test_estado3.json").unlink()

    return True


def test_modo_dios():
    """Test 4: Activación de Modo Dios"""
    print("\n" + "="*60)
    print("TEST 4: Modo Dios")
    print("="*60)

    casino = MartingalaDO_Turbo(
        estado_file="test_estado4.json",
        max_A=350
    )

    # Forzar streak_loss = 4
    casino.streak_loss = 4
    casino.suma_acumulada = 100

    # Calcular nuevo A
    casino.nuevo_A()

    # Verificar modo dios
    assert casino.A == 350, f"Modo Dios debe activarse con A=350, es {casino.A}"

    estado = casino.status()
    assert estado['modo_dios'] == True, "modo_dios debe ser True"

    print(f"✅ Modo Dios activado correctamente")
    print(f"   streak_loss={casino.streak_loss}, A={casino.A}")

    # Limpiar
    if Path("test_estado4.json").exists():
        Path("test_estado4.json").unlink()

    return True


def test_reset_total():
    """Test 5: Reset total cuando suma_acumulada <= 2"""
    print("\n" + "="*60)
    print("TEST 5: Reset Total")
    print("="*60)

    casino = MartingalaDO_Turbo(estado_file="test_estado5.json")

    # Forzar valores
    casino.A = 50
    casino.suma_acumulada = 2

    # Ganar (debería hacer reset)
    casino.ganar()

    # Verificar reset
    assert casino.A == 1, f"A debe resetear a 1, es {casino.A}"
    assert casino.suma_acumulada == 0, "suma_acumulada debe ser 0"

    print(f"✅ Reset total correcto")
    print(f"   A reseteado a 1, suma_acumulada a 0")

    # Limpiar
    if Path("test_estado5.json").exists():
        Path("test_estado5.json").unlink()

    return True


def test_persistencia():
    """Test 6: Guardar y cargar estado"""
    print("\n" + "="*60)
    print("TEST 6: Persistencia")
    print("="*60)

    # Crear y modificar
    casino1 = MartingalaDO_Turbo(estado_file="test_estado6.json")
    casino1.A = 25
    casino1.bankroll = 30000
    casino1.manos = 123
    casino1.wins_totales = 100
    casino1.save_game()

    # Cargar nuevo
    casino2 = MartingalaDO_Turbo(estado_file="test_estado6.json")

    # Verificar
    assert casino2.A == 25, f"A debe ser 25, es {casino2.A}"
    assert casino2.bankroll == 30000, f"bankroll debe ser 30000, es {casino2.bankroll}"
    assert casino2.manos == 123, f"manos debe ser 123, es {casino2.manos}"
    assert casino2.wins_totales == 100, f"wins debe ser 100, es {casino2.wins_totales}"

    print(f"✅ Persistencia correcta")
    print(f"   Estado guardado y cargado correctamente")

    # Limpiar
    if Path("test_estado6.json").exists():
        Path("test_estado6.json").unlink()

    return True


def test_controlador_integrado():
    """Test 7: Controlador Mode3 integrado"""
    print("\n" + "="*60)
    print("TEST 7: Controlador Integrado")
    print("="*60)

    controller = Mode3ABCController_MartingalaDO(
        bankroll_inicial=28000,
        max_A=350
    )

    # Verificar inicialización
    assert controller.A == 1, "A debe iniciar en 1"
    assert controller.B == 1, "B debe iniciar en 1"
    assert controller.C == 1, "C debe iniciar en 1"

    prog = controller.get_progression()
    assert prog == (1, 2, 4), f"Progresión debe ser (1,2,4), es {prog}"

    # Test prepare_clicks
    controller.start_new_signal()
    clics1 = controller.prepare_clicks(1, (0, 0))
    clics2 = controller.prepare_clicks(2, (0, 0))
    clics3 = controller.prepare_clicks(3, (0, 0))

    assert clics1 == 1, f"i1 debe ser 1, es {clics1}"
    assert clics2 == 2, f"i2 debe ser 2, es {clics2}"
    assert clics3 == 4, f"i3 debe ser 4, es {clics3}"

    # Test win
    controller.close_signal("Win 1")

    assert controller.martingala.wins_totales == 1, "Debe tener 1 win"

    print(f"✅ Controlador integrado correcto")
    print(f"   A=B=C={controller.A}")
    print(f"   Progresión: {controller.get_progression()}")

    # Limpiar
    if Path("mode3_martingala_do_state.json").exists():
        Path("mode3_martingala_do_state.json").unlink()

    return True


def test_formula_magica():
    """Test 8: Fórmula mágica dominicana"""
    print("\n" + "="*60)
    print("TEST 8: Fórmula Mágica")
    print("="*60)

    casino = MartingalaDO_Turbo(estado_file="test_estado8.json")

    # Test 1: suma=0, streak=0 → A=1
    casino.suma_acumulada = 0
    casino.streak_loss = 0
    casino.nuevo_A()
    assert casino.A == 1, f"Con suma=0, A debe ser 1, es {casino.A}"
    print(f"✅ Test 1: suma=0, streak=0 → A={casino.A}")

    # Test 2: suma=100, streak=0
    casino.suma_acumulada = 100
    casino.streak_loss = 0
    casino.nuevo_A()
    esperado = int((100 + 3) / 4)
    assert casino.A == esperado, f"Con suma=100, A debe ser {esperado}, es {casino.A}"
    print(f"✅ Test 2: suma=100, streak=0 → A={casino.A}")

    # Test 3: suma=100, streak=2
    casino.suma_acumulada = 100
    casino.streak_loss = 2
    casino.nuevo_A()
    divisor = 4 - min(2 * 0.2, 1.5)
    esperado = int((100 + 3) / divisor)
    assert casino.A == esperado, f"Con suma=100, streak=2, A debe ser {esperado}, es {casino.A}"
    print(f"✅ Test 3: suma=100, streak=2 → A={casino.A}")

    # Test 4: Modo Dios
    casino.suma_acumulada = 1000
    casino.streak_loss = 4
    casino.nuevo_A()
    assert casino.A == 350, f"Modo Dios: A debe ser 350, es {casino.A}"
    print(f"✅ Test 4: Modo Dios → A={casino.A}")

    # Limpiar
    if Path("test_estado8.json").exists():
        Path("test_estado8.json").unlink()

    return True


def run_all_tests():
    """Ejecuta todos los tests"""
    print("\n" + "🇩🇴"*30)
    print("SUITE DE TESTS - MARTINGALA DO TURBO")
    print("🇩🇴"*30)

    tests = [
        ("Inicialización", test_inicializacion),
        ("Win i1", test_win_i1),
        ("Loss Completo", test_loss_completo),
        ("Modo Dios", test_modo_dios),
        ("Reset Total", test_reset_total),
        ("Persistencia", test_persistencia),
        ("Controlador Integrado", test_controlador_integrado),
        ("Fórmula Mágica", test_formula_magica),
    ]

    resultados = []

    for nombre, test_func in tests:
        try:
            resultado = test_func()
            resultados.append((nombre, True, None))
        except AssertionError as e:
            resultados.append((nombre, False, str(e)))
            print(f"❌ {nombre} FALLÓ: {e}")
        except Exception as e:
            resultados.append((nombre, False, f"Error: {e}"))
            print(f"❌ {nombre} ERROR: {e}")

    # Resumen
    print("\n" + "="*60)
    print("RESUMEN DE TESTS")
    print("="*60)

    total = len(resultados)
    exitosos = sum(1 for _, exito, _ in resultados if exito)
    fallidos = total - exitosos

    for nombre, exito, error in resultados:
        if exito:
            print(f"✅ {nombre}")
        else:
            print(f"❌ {nombre}: {error}")

    print("\n" + "-"*60)
    print(f"Total: {total} | Exitosos: {exitosos} | Fallidos: {fallidos}")

    if fallidos == 0:
        print("\n🎉 ¡TODOS LOS TESTS PASARON! 🎉")
        return True
    else:
        print(f"\n⚠️ {fallidos} tests fallaron")
        return False


if __name__ == "__main__":
    import sys

    # Limpiar archivos de test previos
    for i in range(1, 10):
        archivo = Path(f"test_estado{i}.json")
        if archivo.exists():
            archivo.unlink()

    if Path("mode3_martingala_do_state.json").exists():
        Path("mode3_martingala_do_state.json").unlink()

    # Ejecutar tests
    exito = run_all_tests()

    # Limpiar después
    for i in range(1, 10):
        archivo = Path(f"test_estado{i}.json")
        if archivo.exists():
            archivo.unlink()

    if Path("mode3_martingala_do_state.json").exists():
        Path("mode3_martingala_do_state.json").unlink()

    sys.exit(0 if exito else 1)
