#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════
    SISTEMA BACCARAT COMPLETO CON MARTINGALA DO INTEGRADA

    Este archivo muestra cómo integrar el Mode3ABCController_MartingalaDO
    en el sistema completo de Baccarat.

    Para usar el sistema completo de Baccarat del código original,
    simplemente reemplaza la clase Mode3ABCController por
    Mode3ABCController_MartingalaDO
═══════════════════════════════════════════════════════════════
"""

# Importar el controlador integrado
from baccarat_mode3_martingala_do import Mode3ABCController_MartingalaDO

# ═══════════════════════════════════════════════════════════════
# EJEMPLO DE INTEGRACIÓN EN BaccaratSystem
# ═══════════════════════════════════════════════════════════════

"""
INSTRUCCIONES PARA INTEGRAR EN TU SISTEMA BACCARAT:

1. En tu archivo principal de Baccarat, importa el controlador:

   from baccarat_mode3_martingala_do import Mode3ABCController_MartingalaDO

2. En el método _init_click_controller() de BaccaratSystem, reemplaza:

   # ANTES:
   elif NUM_INTENTOS == 3:
       self.mode_ctrl = Mode3ABCController()

   # DESPUÉS:
   elif NUM_INTENTOS == 3:
       self.mode_ctrl = Mode3ABCController_MartingalaDO(
           bankroll_inicial=28000,
           max_A=350
       )

3. ¡Listo! El sistema usará automáticamente la Martingala DO Turbo

═══════════════════════════════════════════════════════════════
DIFERENCIAS Y VENTAJAS DE LA MARTINGALA DO:
═══════════════════════════════════════════════════════════════

MODO ORIGINAL (Mode3ABCController):
- A, B, C calculados por división de balance
- Balance puede ser negativo
- Modo recuperación basado en A > 2

MODO MARTINGALA DO (Mode3ABCController_MartingalaDO):
- A, B, C sincronizados con sistema Martingala DO
- Sistema de 3 niveles: 1A, 2A, 4A
- Fórmula mágica dominicana para calcular nuevo A
- Modo Dios activado en rachas perdedoras (streak_loss >= 4)
- Reset automático cuando suma_acumulada <= 2
- Tracking avanzado de estadísticas
- Auto-guardado cada 50 manos
- Límite inteligente max_A = 350

VENTAJAS:
✅ Recuperación más agresiva en rachas perdedoras
✅ Modo Dios para situaciones críticas
✅ Reset inteligente para volver a crecer
✅ Estadísticas detalladas (ROI, drawdown, etc.)
✅ Persistencia automática del estado
✅ Gráficos ASCII del bankroll

═══════════════════════════════════════════════════════════════
EJEMPLO DE USO COMPLETO:
═══════════════════════════════════════════════════════════════
"""

import asyncio
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("BaccaratDO")


class BaccaratSystemDemoIntegrado:
    """
    Demo simplificado de BaccaratSystem usando Martingala DO
    """

    def __init__(self):
        logger.info("🇩🇴 Iniciando Sistema Baccarat + Martingala DO")

        # Inicializar controlador con Martingala DO
        self.mode_ctrl = Mode3ABCController_MartingalaDO(
            bankroll_inicial=28000,
            max_A=350
        )

        # Estado de señales
        self.mesa_activa = "M1"
        self.senal_activa = None
        self.paso_senal = 0

        logger.info("✅ Sistema inicializado")
        logger.info(f"   Estado: {self.mode_ctrl.get_state_summary()}")

    async def ejecutar_senal(self, patron: list):
        """
        Simula la ejecución de una señal completa

        Args:
            patron: Lista de emojis ['🔴', '🔴', '🔴'] o ['🔵', '🔵', '🔵']
        """
        logger.info(f"\n📊 Nueva señal: {' '.join(patron)}")
        logger.info(f"   Mesa: {self.mesa_activa}")
        logger.info(f"   Estado inicial: {self.mode_ctrl.get_state_summary()}")

        # Iniciar señal
        self.mode_ctrl.start_new_signal()
        self.senal_activa = patron
        self.paso_senal = 0

        # Simular los 3 intentos máximo
        import random

        for intento in range(1, 4):
            # Obtener cantidad de clics
            emoji = patron[intento - 1]
            coord = (100, 200)  # Coordenadas dummy
            clics = self.mode_ctrl.prepare_clicks(intento, coord)

            logger.info(f"\n   🎯 Intento #{intento}")
            logger.info(f"      Apostando: {emoji} x{clics}")
            logger.info(f"      Progresión: {self.mode_ctrl.get_progression()}")

            # Simular resultado (48% win rate)
            gano = random.random() < 0.48

            # Esperar (simulado)
            await asyncio.sleep(0.1)

            if gano:
                # WIN
                logger.info(f"      ✅ WIN en intento #{intento}!")
                self.mode_ctrl.close_signal(f"Win {intento}")

                # Mostrar estado final
                logger.info(f"\n   📈 Estado después del WIN:")
                self.mode_ctrl.martingala.print_status()

                break
            else:
                # MISS
                logger.info(f"      ❌ MISS en intento #{intento}")

                if intento == 3:
                    # LOSS REAL
                    logger.warning(f"      💀 LOSS REAL (3 misses)")
                    self.mode_ctrl.close_signal("Loss")

                    # Mostrar estado final
                    logger.info(f"\n   📉 Estado después del LOSS:")
                    self.mode_ctrl.martingala.print_status()

        # Limpiar señal
        self.senal_activa = None
        self.paso_senal = 0

    async def run_demo(self, num_senales: int = 20):
        """
        Ejecuta demo con N señales

        Args:
            num_senales: Cantidad de señales a simular
        """
        import random

        logger.info(f"\n{'='*60}")
        logger.info(f"🎰 DEMO: {num_senales} señales")
        logger.info(f"{'='*60}\n")

        for i in range(num_senales):
            # Generar patrón aleatorio
            emoji = random.choice(['🔴', '🔵'])
            patron = [emoji] * 3

            # Ejecutar
            await self.ejecutar_senal(patron)

            # Pausa entre señales
            await asyncio.sleep(0.2)

            # Verificar bankroll crítico
            if self.mode_ctrl.martingala.bankroll < 1000:
                logger.error("\n⚠️ BANKROLL CRÍTICO - DETENIENDO DEMO")
                break

        # Estadísticas finales
        logger.info(f"\n{'='*60}")
        logger.info("📊 ESTADÍSTICAS FINALES")
        logger.info(f"{'='*60}\n")

        self.mode_ctrl.martingala.stats_finales()

        # Guardar estado
        self.mode_ctrl.martingala.save_game()
        logger.info(f"\n💾 Estado guardado en: {self.mode_ctrl.martingala.estado_file}")


# ═══════════════════════════════════════════════════════════════
# FUNCIONES DE COMPARACIÓN
# ═══════════════════════════════════════════════════════════════

def comparar_sistemas():
    """
    Compara el rendimiento de ambos sistemas
    """
    print("\n" + "═" * 60)
    print("📊 COMPARACIÓN DE SISTEMAS")
    print("═" * 60 + "\n")

    print("MODO ORIGINAL (Mode3ABCController):")
    print("  • División de balance entre A, B, C")
    print("  • Balance puede ser negativo")
    print("  • Modo recuperación si A > 2")
    print("  • Fórmula: A = B = C = round(|balance| / 3)")
    print()

    print("MODO MARTINGALA DO (Mode3ABCController_MartingalaDO):")
    print("  • Sistema de 3 niveles: 1A, 2A, 4A")
    print("  • Fórmula mágica: A = (suma + 3) / (4 - min(streak×0.2, 1.5))")
    print("  • Modo Dios si streak_loss >= 4 → A = max_A")
    print("  • Reset total si suma_acumulada <= 2")
    print("  • Tracking completo de estadísticas")
    print()

    print("VENTAJAS MARTINGALA DO:")
    print("  ✅ Recuperación más agresiva")
    print("  ✅ Modo Dios para rachas críticas")
    print("  ✅ Reset inteligente")
    print("  ✅ Auto-guardado cada 50 manos")
    print("  ✅ Estadísticas avanzadas (ROI, drawdown)")
    print("  ✅ Gráficos ASCII del progreso")
    print()


# ═══════════════════════════════════════════════════════════════
# GUÍA RÁPIDA DE MÉTODOS
# ═══════════════════════════════════════════════════════════════

def mostrar_guia_rapida():
    """
    Muestra guía rápida de uso
    """
    print("\n" + "═" * 60)
    print("📖 GUÍA RÁPIDA - MARTINGALA DO")
    print("═" * 60 + "\n")

    print("MÉTODOS PRINCIPALES:")
    print()

    print("1. Inicializar:")
    print("   controller = Mode3ABCController_MartingalaDO(")
    print("       bankroll_inicial=28000,")
    print("       max_A=350")
    print("   )")
    print()

    print("2. Obtener progresión actual:")
    print("   i1, i2, i3 = controller.get_progression()")
    print("   # Retorna: (1*A, 2*A, 4*A)")
    print()

    print("3. Preparar clics para intento:")
    print("   clics = controller.prepare_clicks(intento=1, coord=(x, y))")
    print("   # intento: 1, 2 o 3")
    print()

    print("4. Cerrar señal con resultado:")
    print("   controller.close_signal('Win 1')   # Ganó en i1")
    print("   controller.close_signal('Win 2')   # Ganó en i2")
    print("   controller.close_signal('Win 3')   # Ganó en i3")
    print("   controller.close_signal('Loss')    # Perdió los 3")
    print()

    print("5. Ver estado actual:")
    print("   print(controller.get_state_summary())")
    print("   controller.martingala.print_status()")
    print()

    print("6. Estadísticas completas:")
    print("   controller.martingala.stats_finales()")
    print()

    print("7. Acceso directo a la Martingala:")
    print("   controller.martingala.A              # Valor actual de A")
    print("   controller.martingala.bankroll       # Bankroll actual")
    print("   controller.martingala.streak_loss    # Racha de pérdidas")
    print("   controller.martingala.status()       # Dict con todo")
    print()


# ═══════════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════════

async def main():
    """
    Función principal
    """
    import sys

    print("\n🇩🇴🇩🇴🇩🇴 SISTEMA BACCARAT + MARTINGALA DO 🇩🇴🇩🇴🇩🇴\n")
    print("Opciones:")
    print("  1. Ejecutar demo integrado (20 señales)")
    print("  2. Comparar sistemas")
    print("  3. Mostrar guía rápida")
    print()

    if len(sys.argv) > 1:
        opcion = sys.argv[1]
    else:
        opcion = input("Selecciona opción (1/2/3): ").strip()

    if opcion == "1":
        sistema = BaccaratSystemDemoIntegrado()
        await sistema.run_demo(num_senales=20)

    elif opcion == "2":
        comparar_sistemas()

    elif opcion == "3":
        mostrar_guia_rapida()

    else:
        print("❌ Opción inválida")


if __name__ == "__main__":
    asyncio.run(main())
