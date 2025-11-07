#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════
    SISTEMA BACCARAT MODE 3 + MARTINGALA TURBO DOMINICANA
    Versión: 3.0 - Integración Completa

    🇩🇴 MARTINGALA TURBO 3-NIVELES DOMINICANA 🇩🇴

    REGLAS:
    - i1 = A×1 | i2 = A×2 | i3 = A×4  → 3 intentos máximo
    - LOSS REAL solo al perder los 3 seguidos → -7A neto (1+2+4)
    - Al ganar en cualquier nivel → +A neto real
    - Máximo A = 350 (techo para romper más rápido)
    - Bankroll inicial: 28,000

    CARACTERÍSTICAS:
    - Modo Dios (streak_loss >= 4): A = max_A
    - Reset total cuando suma_acumulada <= 2
    - Auto-guardado cada 50 manos
    - Estadísticas detalladas
    - Integración con sistema Baccarat
═══════════════════════════════════════════════════════════════
"""

import json
import os
import time
import math
import logging
from datetime import datetime
from pathlib import Path
from typing import Tuple, Optional, Dict, List

# Configurar logging
logger = logging.getLogger("MartingalaDO")

# ═══════════════════════════════════════════════════════════════
# CLASE PRINCIPAL: MARTINGALA TURBO DOMINICANA
# ═══════════════════════════════════════════════════════════════

class MartingalaDO_Turbo:
    """
    Sistema de Martingala Turbo 3-Niveles Dominicana

    Gestiona apuestas progresivas con recuperación inteligente:
    - 3 niveles: 1A, 2A, 4A (total 7A en loss)
    - Modo Dios activado en rachas perdedoras
    - Balance tracking y auto-ajuste
    """

    def __init__(self, bankroll_inicial: int = 28000, max_A: int = 350,
                 estado_file: str = "martingala_do_turbo.json"):
        """
        Inicializa el sistema de Martingala Turbo

        Args:
            bankroll_inicial: Capital inicial (default: 28,000)
            max_A: Máximo valor de A permitido (default: 350)
            estado_file: Archivo para persistencia de estado
        """
        # Parámetros base
        self.bankroll_inicial = bankroll_inicial
        self.max_A = max_A
        self.estado_file = Path(estado_file)

        # Variables de apuesta
        self.A = 1
        self.suma_acumulada = 0
        self.intentos = 0  # 0 a 2 (índice del intento actual)
        self.mult = [1, 2, 4]  # Multiplicadores para los 3 niveles

        # Estado de racha
        self.streak_loss = 0
        self.racha_actual_wins = 0
        self.max_racha_wins = 0
        self.max_streak_loss = 0

        # Estadísticas
        self.bankroll = bankroll_inicial
        self.manos = 0
        self.wins_totales = 0
        self.loss_real_totales = 0
        self.wins_i3_modo_dios = 0

        # Historial
        self.historial_bank = []
        self.historial_operaciones = []

        # Cargar estado si existe
        self.load_game()

        logger.info("🇩🇴 Martingala Turbo Dominicana iniciada")
        logger.info(f"   Bankroll: {self.bankroll:,} | A={self.A} | max_A={self.max_A}")

    # ───────────────────────────────────────────────────────────
    # Métodos Principales
    # ───────────────────────────────────────────────────────────

    def apuesta_actual(self) -> int:
        """Retorna la apuesta actual según el intento"""
        if self.intentos >= len(self.mult):
            return 0
        return self.A * self.mult[self.intentos]

    def get_progression(self) -> Tuple[int, int, int]:
        """Retorna la progresión completa (i1, i2, i3)"""
        return (self.A * 1, self.A * 2, self.A * 4)

    def ganar(self, intento_ganador: int = None):
        """
        Procesa un WIN en cualquier nivel

        Args:
            intento_ganador: Nivel donde se ganó (0=i1, 1=i2, 2=i3)
        """
        if intento_ganador is None:
            intento_ganador = self.intentos

        self.manos += 1
        self.wins_totales += 1
        self.racha_actual_wins += 1
        self.max_racha_wins = max(self.max_racha_wins, self.racha_actual_wins)

        # Ganancia neta = A (siempre, en cualquier nivel)
        neto = self.A
        self.bankroll += neto
        self.suma_acumulada = max(0, self.suma_acumulada - self.A)

        # Win en i3 con modo dios activo
        if self.intentos == 2 and self.streak_loss >= 4:
            self.wins_i3_modo_dios += 1
            logger.info(f"  🏆 ¡+{neto} NETO EN i3 MODO DIOS! 🔥🔥🔥")

        logger.info(f"🇩🇴 WIN #{intento_ganador+1}: +{neto} | Bank: {self.bankroll:,}")

        # Resetear intentos y racha
        self.intentos = 0
        self.streak_loss = 0

        # Reset total si suma_acumulada muy baja
        if self.suma_acumulada <= 2:
            logger.info("🔥 RESET TOTAL → A=1 → VUELVE A ROMPER EL CASINO 🔥")
            self.A = 1
            self.suma_acumulada = 0
        else:
            self.nuevo_A()

        # Guardar operación
        self._registrar_operacion('WIN', intento_ganador + 1, neto)

        # Auto-guardado y gráfico
        self.save_every_50()
        self.grafico_ascii()

    def perder(self):
        """
        Procesa un MISS en el intento actual
        Si es el tercer miss consecutivo, registra LOSS REAL
        """
        self.manos += 1
        self.racha_actual_wins = 0
        apuesta_perdida = self.apuesta_actual()

        self.intentos += 1

        if self.intentos < 3:
            # Aún hay intentos disponibles
            logger.info(f"🇩🇴 MISS intento {self.intentos}/3 | -{apuesta_perdida}")
        else:
            # LOSS REAL (perdió los 3 intentos)
            self.loss_real_totales += 1
            self.streak_loss += 1
            self.max_streak_loss = max(self.max_streak_loss, self.streak_loss)

            # Calcular pérdida total
            perdida_base = self.A * 7  # 1+2+4
            extra = max(self.A, 3) + (self.A * self.streak_loss // 2)
            total_perdido = perdida_base + extra

            self.suma_acumulada += total_perdido
            self.bankroll -= perdida_base  # Solo restamos los 7A reales

            logger.warning(f"🇩🇴 💀 LOSS REAL #{self.streak_loss} MODO DIOS 🔥")
            logger.warning(f"   Perdido: {perdida_base:,} + extra {extra:,} = {total_perdido:,}")

            # Registrar operación
            self._registrar_operacion('LOSS', 3, -perdida_base)

            # Resetear intentos
            self.intentos = 0

            # Calcular nuevo A
            self.nuevo_A()

            # Auto-guardado y gráfico
            self.save_every_50()
            self.grafico_ascii()

    def nuevo_A(self):
        """
        Calcula nuevo valor de A usando la fórmula mágica dominicana

        Fórmula: A = (suma_acumulada + 3) / (4 - min(streak_loss * 0.2, 1.5))

        Modo Dios: Si streak_loss >= 4, A = max_A
        """
        # Fórmula mágica dominicana
        divisor = 4 - min(self.streak_loss * 0.2, 1.5)
        self.A = max(1, int((self.suma_acumulada + 3) / divisor))

        # Aplicar límite máximo
        self.A = min(self.A, self.max_A)

        # Modo Dios activado
        if self.streak_loss >= 4:
            self.A = self.max_A
            logger.warning(f"  ⚡ MODO DIOS ACTIVADO ⚡ A = {self.A} 💪")

    # ───────────────────────────────────────────────────────────
    # Métodos de Estado y Estadísticas
    # ───────────────────────────────────────────────────────────

    def status(self) -> Dict:
        """
        Retorna diccionario con estado actual completo

        Returns:
            Dict con todas las métricas importantes
        """
        faltan_50k = self.wins_faltan_50k()
        profit = self.bankroll - self.bankroll_inicial
        win_rate = (self.wins_totales / self.manos * 100) if self.manos > 0 else 0.0

        estado = {
            'A': self.A,
            'apuesta_actual': self.apuesta_actual(),
            'progression': self.get_progression(),
            'suma_acumulada': self.suma_acumulada,
            'bankroll': self.bankroll,
            'profit': profit,
            'manos': self.manos,
            'wins': self.wins_totales,
            'losses': self.loss_real_totales,
            'win_rate': win_rate,
            'streak_loss': self.streak_loss,
            'max_streak_loss': self.max_streak_loss,
            'racha_wins': self.racha_actual_wins,
            'max_racha_wins': self.max_racha_wins,
            'wins_i3_modo_dios': self.wins_i3_modo_dios,
            'faltan_50k': faltan_50k,
            'modo_dios': self.streak_loss >= 4
        }

        return estado

    def print_status(self):
        """Imprime estado actual en formato bonito"""
        estado = self.status()

        print("🇩🇴" * 30)
        print(f"  APUESTA ACTUAL: {estado['apuesta_actual']:,} 💰")
        print(f"  Progresión: {estado['progression']}")
        print(f"  suma_acumulada: {estado['suma_acumulada']:,}")
        print(f"  A actual: {estado['A']}")
        print(f"  BANKROLL: {estado['bankroll']:,} 💸 (Profit: {estado['profit']:+,})")
        print(f"  Faltan {estado['faltan_50k']} wins pa' 50K 🔥")
        print(f"  Mano #{estado['manos']} | Win i3 ModoDios: {estado['wins_i3_modo_dios']}")
        print(f"  Win Rate: {estado['win_rate']:.2f}% ({estado['wins']}W / {estado['losses']}L)")

        if estado['modo_dios']:
            print("  ⚠️ ⚡ MODO DIOS ACTIVADO ⚡ ⚠️")

        if estado['bankroll'] < 10000:
            print("  ⚠️ BANKROLL BAJO PAPÁ, MODO DIOS TE SALVA ⚠️")

        if estado['suma_acumulada'] <= 2:
            print("  🔥 RESET TOTAL DISPONIBLE → VUELVE A ROMPER 🔥")

        print("🇩🇴" * 30)
        print()

    def stats_finales(self):
        """Imprime estadísticas finales completas"""
        profit = self.bankroll - self.bankroll_inicial
        drawdown = self.bankroll_inicial - min(self.historial_bank + [self.bankroll])

        print("\n🔥🔥🔥 ESTADÍSTICAS FINALES TURBO 3-NIVELES 🔥🔥🔥")
        print(f"  Profit neto: {profit:+,} 💰")
        print(f"  ROI: {(profit / self.bankroll_inicial * 100):+.2f}%")
        print(f"  Peor drawdown: -{drawdown:,}")
        print(f"  Racha máxima loss: {self.max_streak_loss}")
        print(f"  Racha máxima wins: {self.max_racha_wins}")
        print(f"  Wins en i3 Modo Dios: {self.wins_i3_modo_dios} 🏆")
        print(f"  Total manos: {self.manos}")
        print(f"  Win rate: {(self.wins_totales/(self.manos or 1)*100):.2f}%")
        print(f"  Wins: {self.wins_totales} | Losses: {self.loss_real_totales}")

    def wins_faltan_50k(self) -> int:
        """Calcula cuántos wins faltan para llegar a 50K"""
        objetivo = 50000
        if self.bankroll >= objetivo:
            return 0

        faltan = max(0, math.ceil((objetivo - self.bankroll) / self.A))
        return faltan

    def grafico_ascii(self):
        """Genera gráfico ASCII del bankroll cada 100 manos"""
        if self.manos % 100 == 0 and self.manos > 0:
            self.historial_bank.append(self.bankroll)

            # Generar barras ASCII
            bars = ""
            for nivel in range(20000, 60000, 2000):
                if self.bankroll >= nivel:
                    bars += "█"
                else:
                    bars += "░"

            logger.info(f"  BANKROLL GRAPH → {self.bankroll:,} {bars}")

    # ───────────────────────────────────────────────────────────
    # Persistencia de Estado
    # ───────────────────────────────────────────────────────────

    def save_every_50(self):
        """Auto-guardado cada 50 manos"""
        if self.manos % 50 == 0 and self.manos > 0:
            self.save_game()

    def save_game(self):
        """Guarda estado completo en JSON"""
        try:
            data = {
                "fecha": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "manos": self.manos,
                "A": self.A,
                "suma_acumulada": self.suma_acumulada,
                "bankroll": self.bankroll,
                "bankroll_inicial": self.bankroll_inicial,
                "streak_loss": self.streak_loss,
                "racha_actual_wins": self.racha_actual_wins,
                "max_racha_wins": self.max_racha_wins,
                "max_streak_loss": self.max_streak_loss,
                "wins_i3_modo_dios": self.wins_i3_modo_dios,
                "wins_totales": self.wins_totales,
                "loss_real_totales": self.loss_real_totales,
                "historial_bank": self.historial_bank[-50:],  # Últimos 50
                "historial_operaciones": self.historial_operaciones[-100:]  # Últimas 100
            }

            with open(self.estado_file, "w") as f:
                json.dump(data, f, indent=2)

            logger.debug(f"  💾 Auto-guardado en {self.estado_file}")

        except Exception as e:
            logger.error(f"Error guardando estado: {e}")

    def load_game(self):
        """Carga estado desde JSON si existe"""
        try:
            if self.estado_file.exists():
                with open(self.estado_file) as f:
                    data = json.load(f)

                self.A = data.get("A", 1)
                self.suma_acumulada = data.get("suma_acumulada", 0)
                self.bankroll = data.get("bankroll", self.bankroll_inicial)
                self.bankroll_inicial = data.get("bankroll_inicial", self.bankroll_inicial)
                self.streak_loss = data.get("streak_loss", 0)
                self.racha_actual_wins = data.get("racha_actual_wins", 0)
                self.max_racha_wins = data.get("max_racha_wins", 0)
                self.max_streak_loss = data.get("max_streak_loss", 0)
                self.manos = data.get("manos", 0)
                self.wins_i3_modo_dios = data.get("wins_i3_modo_dios", 0)
                self.wins_totales = data.get("wins_totales", 0)
                self.loss_real_totales = data.get("loss_real_totales", 0)
                self.historial_bank = data.get("historial_bank", [])
                self.historial_operaciones = data.get("historial_operaciones", [])

                logger.info(f"  ✅ Estado cargado desde {self.estado_file}")
                logger.info(f"     Mano #{self.manos} | Bank: {self.bankroll:,} | A={self.A}")

        except Exception as e:
            logger.warning(f"No se pudo cargar estado: {e}")

    def _registrar_operacion(self, tipo: str, intento: int, resultado: int):
        """Registra operación en historial"""
        operacion = {
            'timestamp': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            'mano': self.manos,
            'tipo': tipo,
            'intento': intento,
            'A': self.A,
            'apuesta': self.apuesta_actual() if tipo != 'LOSS' else self.A * 7,
            'resultado': resultado,
            'bankroll': self.bankroll,
            'streak_loss': self.streak_loss
        }

        self.historial_operaciones.append(operacion)


# ═══════════════════════════════════════════════════════════════
# CONTROLADOR MODE3 INTEGRADO CON MARTINGALA DO
# ═══════════════════════════════════════════════════════════════

class Mode3ABCController_MartingalaDO:
    """
    Controlador Mode3 que utiliza Martingala Turbo Dominicana

    Integra la gestión avanzada de la Martingala DO con el sistema ABC:
    - Sincroniza A, B, C con la Martingala
    - Usa progresión de 3 niveles
    - Mantiene tracking de balance
    """

    def __init__(self, bankroll_inicial: int = 28000, max_A: int = 350):
        """
        Inicializa controlador integrado

        Args:
            bankroll_inicial: Capital inicial
            max_A: Máximo valor de A
        """
        # Crear instancia de Martingala DO
        self.martingala = MartingalaDO_Turbo(
            bankroll_inicial=bankroll_inicial,
            max_A=max_A,
            estado_file="mode3_martingala_do_state.json"
        )

        # Variables ABC sincronizadas
        self.A = self.martingala.A
        self.B = self.martingala.A
        self.C = self.martingala.A

        # Balance tracking (heredado de Martingala)
        self.balance = self.martingala.suma_acumulada
        self.modo_recuperacion = self.martingala.streak_loss > 0

        # Sistema de entrenamiento
        self.train_mode = False
        self.train_queue = []
        self.train_activation_time = 0.0
        self._click_this_signal = True

        logger.info("🇩🇴 Mode3 + Martingala DO Turbo inicializado")
        logger.info(f"   A=B=C={self.A} | Balance: {self.balance}")

    def get_progression(self) -> Tuple[int, int, int]:
        """Retorna progresión (i1, i2, i3)"""
        return self.martingala.get_progression()

    def get_state_summary(self) -> str:
        """Resumen del estado actual"""
        prog = self.get_progression()
        estado = self.martingala.status()

        return (f"A=B=C={self.A}, bal={self.balance}, "
                f"MR={self.modo_recuperacion}, prog={prog}, "
                f"bank={estado['bankroll']:,}, "
                f"ModoDios={estado['modo_dios']}")

    def start_new_signal(self) -> bool:
        """Inicia nueva señal"""
        self._click_this_signal = True
        return True

    def prepare_clicks(self, intento: int, coord: Tuple[int, int]) -> int:
        """
        Calcula clics para el intento actual

        Args:
            intento: Número de intento (1, 2 o 3)
            coord: Coordenadas (no usado, para compatibilidad)

        Returns:
            Cantidad de clics a ejecutar
        """
        if not self._click_this_signal:
            return 0

        prog = self.get_progression()
        return prog[intento - 1]

    def close_signal(self, outcome: str):
        """
        Cierra señal y actualiza estado

        Args:
            outcome: "Win 1", "Win 2", "Win 3", o "Loss"
        """
        if not self._click_this_signal:
            return

        # Procesar en Martingala DO
        if outcome == "Loss":
            # Perder los 3 intentos
            self.martingala.perder()
        elif outcome.startswith("Win"):
            # Ganar en algún nivel
            win_level = int(outcome.split()[-1])
            self.martingala.intentos = win_level - 1
            self.martingala.ganar(win_level - 1)

        # Sincronizar variables ABC
        self._sync_abc()

        # Activar train en WIN
        if outcome.startswith("Win"):
            self.activate_train_mode()

        logger.info(f"[Mode3-DO] {outcome} → {self.get_state_summary()}")

    def _sync_abc(self):
        """Sincroniza A, B, C con el estado de Martingala"""
        self.A = self.martingala.A
        self.B = self.martingala.A
        self.C = self.martingala.A
        self.balance = self.martingala.suma_acumulada
        self.modo_recuperacion = self.martingala.streak_loss >= 4

    # ───────────────────────────────────────────────────────────
    # Sistema de Entrenamiento (para compatibilidad con Baccarat)
    # ───────────────────────────────────────────────────────────

    def activate_train_mode(self):
        """Activa modo entrenamiento"""
        self.train_mode = True
        self.train_activation_time = time.time()

    def deactivate_train_mode(self):
        """Desactiva modo entrenamiento"""
        self.train_mode = False

    def enqueue_training(self, mesa_nombre: str):
        """Encola entrenamiento para una mesa"""
        if mesa_nombre not in self.train_queue:
            self.train_queue.append(mesa_nombre)

    def process_training_queue(self):
        """Procesa cola de entrenamiento"""
        if not self.train_mode or not self.train_queue:
            return
        if time.time() - self.train_activation_time < 2.0:
            return
        self.train_queue.pop(0)

    def check_and_update_train_mode(self):
        """Verifica y actualiza modo entrenamiento"""
        if self.train_mode and time.time() - self.train_activation_time > 5.0:
            self.deactivate_train_mode()


# ═══════════════════════════════════════════════════════════════
# SIMULADOR PARA PRUEBAS
# ═══════════════════════════════════════════════════════════════

def simular_modo_standalone(num_manos: int = 1000, win_rate: float = 0.48):
    """
    Simula Martingala DO en modo standalone

    Args:
        num_manos: Número de manos a simular
        win_rate: Tasa de victorias (0.48 = 48%)
    """
    import random

    print("\n" + "═" * 60)
    print("🎰 SIMULACIÓN MARTINGALA DO TURBO 3-NIVELES")
    print(f"   Manos: {num_manos} | Win Rate: {win_rate:.1%}")
    print("═" * 60 + "\n")

    casino = MartingalaDO_Turbo()

    for i in range(num_manos):
        # Mostrar estado cada 100 manos
        if i % 100 == 0:
            casino.print_status()

        # Simular resultado
        gano = random.random() < win_rate

        if gano:
            casino.ganar()
        else:
            casino.perder()

        # Parar si bankroll muy bajo
        if casino.bankroll < 1000:
            print("\n⚠️ BANKROLL CRÍTICO - DETENIENDO SIMULACIÓN\n")
            break

    # Estadísticas finales
    casino.stats_finales()
    casino.save_game()


def simular_modo_integrado(num_senales: int = 100, win_rate: float = 0.48):
    """
    Simula Mode3 integrado con Martingala DO

    Args:
        num_senales: Número de señales a simular
        win_rate: Tasa de victorias
    """
    import random

    print("\n" + "═" * 60)
    print("🎰 SIMULACIÓN MODE3 + MARTINGALA DO INTEGRADO")
    print(f"   Señales: {num_senales} | Win Rate: {win_rate:.1%}")
    print("═" * 60 + "\n")

    controller = Mode3ABCController_MartingalaDO()

    for senal in range(num_senales):
        # Mostrar estado cada 10 señales
        if senal % 10 == 0:
            print(f"\n📊 Señal #{senal}")
            print(f"   {controller.get_state_summary()}")
            controller.martingala.print_status()

        controller.start_new_signal()

        # Simular los 3 intentos
        for intento in range(1, 4):
            clics = controller.prepare_clicks(intento, (0, 0))

            # Simular resultado
            gano = random.random() < win_rate

            if gano:
                controller.close_signal(f"Win {intento}")
                break
            elif intento == 3:
                controller.close_signal("Loss")

        # Parar si bankroll muy bajo
        if controller.martingala.bankroll < 1000:
            print("\n⚠️ BANKROLL CRÍTICO - DETENIENDO SIMULACIÓN\n")
            break

    # Estadísticas finales
    controller.martingala.stats_finales()
    controller.martingala.save_game()


# ═══════════════════════════════════════════════════════════════
# MAIN - EJEMPLOS DE USO
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    import sys

    # Configurar logging para ejemplo
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )

    print("\n🇩🇴🇩🇴🇩🇴 MARTINGALA TURBO DOMINICANA 3-NIVELES 🇩🇴🇩🇴🇩🇴\n")
    print("Opciones:")
    print("  1. Simular Martingala DO standalone (1000 manos)")
    print("  2. Simular Mode3 integrado (100 señales)")
    print("  3. Uso manual interactivo")
    print()

    if len(sys.argv) > 1:
        opcion = sys.argv[1]
    else:
        opcion = input("Selecciona opción (1/2/3): ").strip()

    if opcion == "1":
        simular_modo_standalone(num_manos=1000, win_rate=0.48)

    elif opcion == "2":
        simular_modo_integrado(num_senales=100, win_rate=0.48)

    elif opcion == "3":
        print("\n📖 USO MANUAL:\n")
        print("# Crear instancia")
        print("casino = MartingalaDO_Turbo()")
        print()
        print("# Ver estado")
        print("casino.print_status()")
        print()
        print("# Cuando ganes")
        print("casino.ganar()")
        print()
        print("# Cuando pierdas")
        print("casino.perder()")
        print()
        print("# Estadísticas")
        print("casino.stats_finales()")
        print()
        print("# Integración con Mode3:")
        print("controller = Mode3ABCController_MartingalaDO()")
        print("controller.start_new_signal()")
        print("clics = controller.prepare_clicks(intento=1, coord=(0,0))")
        print("controller.close_signal('Win 1')  # o 'Loss'")

    else:
        print("❌ Opción inválida")
