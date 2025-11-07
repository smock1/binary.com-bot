# 🇩🇴 Martingala Turbo Dominicana - Sistema de 3 Niveles

## 📋 Descripción

Sistema avanzado de gestión de apuestas basado en Martingala con progresión de 3 niveles, diseñado específicamente para el juego de Baccarat. Combina recuperación agresiva, modo "Dios" para rachas críticas, y reset inteligente para maximizar ganancias.

## 🎯 Características Principales

### Sistema de 3 Niveles
- **i1 = A × 1** - Primera apuesta
- **i2 = A × 2** - Segunda apuesta (si i1 falla)
- **i3 = A × 4** - Tercera apuesta (si i2 falla)
- **Total en Loss: 7A** (1 + 2 + 4)

### Modo Dios ⚡
Cuando `streak_loss >= 4`:
- A = max_A (350 por defecto)
- Apuestas máximas para recuperación rápida
- Mayor probabilidad de wins en i3

### Reset Inteligente 🔄
Cuando `suma_acumulada <= 2`:
- A vuelve a 1
- Sistema reinicia desde cero
- Listo para nueva fase de crecimiento

### Fórmula Mágica Dominicana 🧮
```python
divisor = 4 - min(streak_loss * 0.2, 1.5)
A = (suma_acumulada + 3) / divisor
A = min(A, max_A)
```

## 📦 Instalación

### Archivos Incluidos
1. `baccarat_mode3_martingala_do.py` - Sistema principal
2. `baccarat_system_integrado.py` - Ejemplo de integración
3. `MARTINGALA_DO_README.md` - Esta documentación

### Dependencias
```bash
# Solo librería estándar de Python 3.7+
# No requiere instalación de paquetes externos
```

## 🚀 Uso Rápido

### Modo Standalone

```python
from baccarat_mode3_martingala_do import MartingalaDO_Turbo

# Crear instancia
casino = MartingalaDO_Turbo(
    bankroll_inicial=28000,
    max_A=350
)

# Ver estado inicial
casino.print_status()

# Cuando ganes
casino.ganar()  # Auto-detecta el nivel

# Cuando pierdas
casino.perder()  # Avanza al siguiente nivel o registra LOSS

# Estadísticas finales
casino.stats_finales()
```

### Modo Integrado con Baccarat (Mode3)

```python
from baccarat_mode3_martingala_do import Mode3ABCController_MartingalaDO

# Crear controlador
controller = Mode3ABCController_MartingalaDO(
    bankroll_inicial=28000,
    max_A=350
)

# Iniciar señal
controller.start_new_signal()

# Para cada intento (1, 2, 3)
for intento in range(1, 4):
    # Obtener cantidad de clics
    clics = controller.prepare_clicks(intento, coord=(x, y))

    # Ejecutar apuesta...

    # Procesar resultado
    if gano:
        controller.close_signal(f"Win {intento}")
        break
    elif intento == 3:
        controller.close_signal("Loss")

# Ver estado
print(controller.get_state_summary())
controller.martingala.print_status()
```

## 🎮 Ejemplos Prácticos

### Ejemplo 1: Simulación Standalone

```bash
python baccarat_mode3_martingala_do.py 1
```

Ejecuta simulación de 1000 manos con win rate 48%.

### Ejemplo 2: Simulación Integrada

```bash
python baccarat_mode3_martingala_do.py 2
```

Ejecuta 100 señales completas del Mode3.

### Ejemplo 3: Demo Completo

```bash
python baccarat_system_integrado.py 1
```

Ejecuta 20 señales con el sistema completo integrado.

## 📊 Estructura de Datos

### Estado del Sistema

```python
estado = {
    'A': 10,                      # Valor actual de A
    'apuesta_actual': 20,         # A × multiplicador actual
    'progression': (10, 20, 40),  # Progresión completa
    'suma_acumulada': 150,        # Balance a recuperar
    'bankroll': 29500,            # Capital actual
    'profit': 1500,               # Ganancia neta
    'manos': 234,                 # Total de manos jugadas
    'wins': 178,                  # Wins totales
    'losses': 56,                 # Losses totales
    'win_rate': 76.07,            # Porcentaje de wins
    'streak_loss': 2,             # Racha actual de pérdidas
    'max_streak_loss': 6,         # Peor racha
    'wins_i3_modo_dios': 12,      # Wins en i3 durante Modo Dios
    'modo_dios': False            # Modo Dios activo
}
```

### Persistencia Automática

Archivo JSON guardado automáticamente cada 50 manos:

```json
{
  "fecha": "2025-11-07 12:34:56",
  "manos": 234,
  "A": 10,
  "suma_acumulada": 150,
  "bankroll": 29500,
  "streak_loss": 2,
  "wins_totales": 178,
  "loss_real_totales": 56,
  "historial_bank": [28000, 28500, 29000, 29500],
  "historial_operaciones": [...]
}
```

## 🔧 Configuración Avanzada

### Parámetros Personalizables

```python
casino = MartingalaDO_Turbo(
    bankroll_inicial=50000,     # Capital inicial
    max_A=500,                  # Máximo valor de A
    estado_file="mi_estado.json"  # Archivo de persistencia
)
```

### Modificar Multiplicadores

```python
# En la clase MartingalaDO_Turbo.__init__()
self.mult = [1, 3, 9]  # Progresión más agresiva (1, 3, 9)
```

### Ajustar Fórmula Mágica

```python
# En el método nuevo_A()
divisor = 3.5 - min(self.streak_loss * 0.25, 2.0)
```

## 📈 Estadísticas y Análisis

### Métricas Clave

```python
# Obtener estado completo
estado = casino.status()

# Imprimir estadísticas
casino.print_status()

# Estadísticas finales detalladas
casino.stats_finales()
```

### Output Ejemplo

```
🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴
  APUESTA ACTUAL: 40 💰
  Progresión: (10, 20, 40)
  suma_acumulada: 150
  A actual: 10
  BANKROLL: 29,500 💸 (Profit: +1,500)
  Faltan 205 wins pa' 50K 🔥
  Mano #234 | Win i3 ModoDios: 12
  Win Rate: 76.07% (178W / 56L)
🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴
```

## 🎲 Integración con Sistema Baccarat

### Paso 1: Importar

```python
from baccarat_mode3_martingala_do import Mode3ABCController_MartingalaDO
```

### Paso 2: Reemplazar Controlador

En tu `BaccaratSystem.__init__()`:

```python
def _init_click_controller(self):
    if NUM_INTENTOS == 3:
        # ANTES:
        # self.mode_ctrl = Mode3ABCController()

        # DESPUÉS:
        self.mode_ctrl = Mode3ABCController_MartingalaDO(
            bankroll_inicial=28000,
            max_A=350
        )
```

### Paso 3: ¡Listo!

El sistema usará automáticamente la Martingala DO Turbo con todas sus ventajas.

## 🆚 Comparación con Sistema Original

### Mode3ABCController Original

- ✅ División de balance entre A, B, C
- ✅ Balance puede ser negativo
- ⚠️ Recuperación lineal
- ⚠️ Sin tracking detallado

### Mode3ABCController_MartingalaDO

- ✅ Sistema de 3 niveles optimizado
- ✅ Fórmula mágica dominicana
- ✅ Modo Dios para rachas críticas
- ✅ Reset inteligente
- ✅ Estadísticas completas (ROI, drawdown)
- ✅ Auto-guardado cada 50 manos
- ✅ Gráficos ASCII del progreso

## 🔍 Debugging y Logging

### Activar Logging Detallado

```python
import logging

logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
```

### Logs Importantes

- `[MODE3-DO]` - Eventos del controlador integrado
- `[MartingalaDO]` - Eventos de la Martingala
- `🇩🇴 WIN` - Wins registrados
- `🇩🇴 💀 LOSS REAL` - Losses completos
- `⚡ MODO DIOS ACTIVADO` - Modo crítico activado

## ⚠️ Consideraciones Importantes

### Gestión de Riesgo

1. **Bankroll Mínimo**: 28,000 recomendado
2. **Max A**: Ajustar según capital (350 default)
3. **Modo Dios**: Se activa automáticamente en rachas de 4+ losses
4. **Stop Loss**: Considerar detener si bankroll < 10,000

### Mejores Prácticas

```python
# 1. Cargar estado existente
casino = MartingalaDO_Turbo()  # Auto-carga si existe

# 2. Verificar bankroll antes de jugar
if casino.bankroll < 10000:
    print("⚠️ BANKROLL BAJO - Considerar pausa")

# 3. Revisar Modo Dios
estado = casino.status()
if estado['modo_dios']:
    print("⚡ Modo Dios activo - Apuestas máximas")

# 4. Guardar después de sesión larga
casino.save_game()

# 5. Revisar estadísticas regularmente
if casino.manos % 100 == 0:
    casino.print_status()
```

## 🐛 Solución de Problemas

### Problema: Estado no se guarda

**Solución:**
```python
# Forzar guardado manual
casino.save_game()

# Verificar permisos de archivo
import os
print(os.access("martingala_do_turbo.json", os.W_OK))
```

### Problema: A crece demasiado rápido

**Solución:**
```python
# Reducir max_A
casino = MartingalaDO_Turbo(max_A=200)

# O ajustar fórmula mágica (ver Configuración Avanzada)
```

### Problema: Muchos losses consecutivos

**Solución:**
```python
# El Modo Dios se activa automáticamente
# Verificar estado:
estado = casino.status()
print(f"Modo Dios: {estado['modo_dios']}")
print(f"Streak Loss: {estado['streak_loss']}")

# Considerar pausa si streak_loss > 8
if estado['streak_loss'] > 8:
    print("⚠️ Racha muy larga - Considerar pausa")
```

## 📚 API Completa

### Clase MartingalaDO_Turbo

#### Métodos Principales

- `__init__(bankroll_inicial, max_A, estado_file)` - Constructor
- `ganar(intento_ganador)` - Procesa WIN
- `perder()` - Procesa MISS/LOSS
- `apuesta_actual()` - Retorna apuesta actual
- `get_progression()` - Retorna (i1, i2, i3)
- `status()` - Dict con estado completo
- `print_status()` - Imprime estado bonito
- `stats_finales()` - Estadísticas completas
- `save_game()` - Guarda estado
- `load_game()` - Carga estado

#### Atributos Importantes

- `A` - Valor base actual
- `bankroll` - Capital actual
- `suma_acumulada` - Balance a recuperar
- `streak_loss` - Racha de pérdidas
- `manos` - Total manos jugadas
- `wins_totales` - Total de wins
- `loss_real_totales` - Total de losses

### Clase Mode3ABCController_MartingalaDO

#### Métodos Principales

- `__init__(bankroll_inicial, max_A)` - Constructor
- `start_new_signal()` - Inicia nueva señal
- `prepare_clicks(intento, coord)` - Calcula clics
- `close_signal(outcome)` - Cierra con resultado
- `get_progression()` - Retorna progresión
- `get_state_summary()` - Resumen de estado

#### Atributos Importantes

- `martingala` - Instancia de MartingalaDO_Turbo
- `A, B, C` - Sincronizados con martingala.A
- `balance` - Sincronizado con suma_acumulada

## 🤝 Contribuciones

Para reportar bugs o sugerir mejoras, por favor abre un issue en el repositorio.

## 📄 Licencia

Este código es parte del proyecto Binary.com Bot y sigue la misma licencia.

## 👨‍💻 Autor

Basado en el sistema Martingala Turbo Dominicana original, adaptado para integración con el sistema Baccarat Mode 3.

---

**¡A romper el casino! 🇩🇴🔥💰**
