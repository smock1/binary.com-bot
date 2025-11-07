# 🚀 Quick Start - Martingala DO Turbo para Mode 3

## ✅ Todo Implementado

Se ha creado una implementación completa de la **Martingala Turbo Dominicana 3-Niveles** integrada con el sistema **Mode 3** de Baccarat.

## 📁 Archivos Creados

1. **`baccarat_mode3_martingala_do.py`** - Sistema principal (748 líneas)
   - Clase `MartingalaDO_Turbo` - Gestión completa de Martingala
   - Clase `Mode3ABCController_MartingalaDO` - Controlador integrado
   - Simuladores incluidos

2. **`baccarat_system_integrado.py`** - Ejemplo de integración (407 líneas)
   - Demo completo del sistema
   - Comparación con sistema original
   - Guía rápida de uso

3. **`MARTINGALA_DO_README.md`** - Documentación completa
   - Descripción detallada
   - API completa
   - Ejemplos de uso
   - Troubleshooting

4. **`test_martingala_do.py`** - Suite de tests
   - 8 tests automatizados
   - ✅ Todos pasaron correctamente

5. **`QUICK_START.md`** - Este archivo

## ⚡ Uso Inmediato

### Opción 1: Modo Standalone (Simulación)

```bash
# Simular 1000 manos
python3 baccarat_mode3_martingala_do.py 1

# Simular 100 señales Mode3
python3 baccarat_mode3_martingala_do.py 2
```

### Opción 2: Demo Integrado

```bash
# Demo completo con 20 señales
python3 baccarat_system_integrado.py 1

# Ver comparación de sistemas
python3 baccarat_system_integrado.py 2

# Ver guía rápida
python3 baccarat_system_integrado.py 3
```

### Opción 3: Tests

```bash
# Ejecutar suite de tests
python3 test_martingala_do.py
```

## 🔧 Integración con Tu Sistema Baccarat

### Paso 1: Importar

```python
from baccarat_mode3_martingala_do import Mode3ABCController_MartingalaDO
```

### Paso 2: Reemplazar en BaccaratSystem

En el método `_init_click_controller()`:

```python
def _init_click_controller(self):
    if NUM_INTENTOS == 3:
        # USAR MARTINGALA DO
        self.mode_ctrl = Mode3ABCController_MartingalaDO(
            bankroll_inicial=28000,
            max_A=350
        )
    elif NUM_INTENTOS == 6:
        self.mode_ctrl = Mode6ClickController()
```

### Paso 3: ¡Listo!

El resto del código funciona igual, solo que ahora usa la Martingala DO con:
- ✅ Sistema de 3 niveles (1A, 2A, 4A)
- ✅ Modo Dios automático
- ✅ Reset inteligente
- ✅ Estadísticas avanzadas
- ✅ Auto-guardado

## 📊 Características Principales

### Sistema de 3 Niveles
```
i1 = A × 1
i2 = A × 2
i3 = A × 4
Total en Loss: 7A
```

### Modo Dios ⚡
```python
if streak_loss >= 4:
    A = max_A  # 350 por defecto
    # Apuestas máximas para recuperación rápida
```

### Reset Inteligente 🔄
```python
if suma_acumulada <= 2:
    A = 1
    # Sistema reinicia desde cero
```

### Fórmula Mágica 🧮
```python
divisor = 4 - min(streak_loss * 0.2, 1.5)
A = (suma_acumulada + 3) / divisor
A = min(A, max_A)
```

## 🎮 Ejemplo de Uso en Código

```python
# Crear controlador
controller = Mode3ABCController_MartingalaDO(
    bankroll_inicial=28000,
    max_A=350
)

# Iniciar señal
controller.start_new_signal()

# Para cada intento
for intento in range(1, 4):
    # Obtener clics
    clics = controller.prepare_clicks(intento, coord=(x, y))

    # Ejecutar apuesta...
    # resultado = ejecutar_apuesta(clics)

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

## 📈 Estadísticas en Tiempo Real

```python
# Obtener estado completo
estado = controller.martingala.status()

print(f"A actual: {estado['A']}")
print(f"Progresión: {estado['progression']}")
print(f"Bankroll: {estado['bankroll']:,}")
print(f"Profit: {estado['profit']:+,}")
print(f"Win Rate: {estado['win_rate']:.2f}%")
print(f"Modo Dios: {estado['modo_dios']}")
```

## 🔍 Monitoreo

### Ver Estadísticas Detalladas
```python
controller.martingala.print_status()
```

Output:
```
🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴
  APUESTA ACTUAL: 40 💰
  Progresión: (10, 20, 40)
  suma_acumulada: 150
  A actual: 10
  BANKROLL: 29,500 💸 (Profit: +1,500)
  Faltan 205 wins pa' 50K 🔥
  Mano #234 | Win i3 ModoDios: 12
  Win Rate: 76.07% (178W / 56L)
🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴🇩🇴
```

### Estadísticas Finales
```python
controller.martingala.stats_finales()
```

Output:
```
🔥🔥🔥 ESTADÍSTICAS FINALES TURBO 3-NIVELES 🔥🔥🔥
  Profit neto: +1,500 💰
  ROI: +5.36%
  Peor drawdown: -1,200
  Racha máxima loss: 6
  Racha máxima wins: 23
  Wins en i3 Modo Dios: 12 🏆
  Total manos: 234
  Win rate: 76.07%
  Wins: 178 | Losses: 56
```

## 💾 Persistencia Automática

El sistema guarda automáticamente cada 50 manos en:
- `martingala_do_turbo.json` (modo standalone)
- `mode3_martingala_do_state.json` (modo integrado)

### Cargar Estado Anterior

```python
# Se carga automáticamente al crear la instancia
casino = MartingalaDO_Turbo()  # Carga si existe

# O forzar guardado
casino.save_game()
```

## 🆚 Ventajas vs Sistema Original

| Característica | Original | Martingala DO |
|----------------|----------|---------------|
| Progresión | Variable | 1A, 2A, 4A |
| Balance | Puede ser negativo | suma_acumulada |
| Recuperación | Lineal | Exponencial |
| Modo crítico | A > 2 | Modo Dios (streak >= 4) |
| Reset | Manual | Automático (suma <= 2) |
| Estadísticas | Básicas | Completas (ROI, drawdown) |
| Persistencia | Manual | Auto cada 50 manos |
| Gráficos | No | ASCII del bankroll |

## ⚙️ Configuración Avanzada

### Cambiar Parámetros

```python
controller = Mode3ABCController_MartingalaDO(
    bankroll_inicial=50000,  # Más capital
    max_A=500                # Techo más alto
)
```

### Modificar Multiplicadores

En `MartingalaDO_Turbo.__init__()`:
```python
self.mult = [1, 3, 9]  # Más agresivo (1, 3, 9 en vez de 1, 2, 4)
```

### Ajustar Fórmula

En `MartingalaDO_Turbo.nuevo_A()`:
```python
divisor = 3.5 - min(self.streak_loss * 0.25, 2.0)
```

## 🐛 Troubleshooting

### Problema: A crece muy rápido

**Solución**: Reducir `max_A`
```python
controller = Mode3ABCController_MartingalaDO(max_A=200)
```

### Problema: Muchos losses

**Verificar Modo Dios**:
```python
estado = controller.martingala.status()
if estado['modo_dios']:
    print("⚡ Modo Dios activo - Sistema en recuperación")
```

### Problema: Estado no se guarda

**Forzar guardado**:
```python
controller.martingala.save_game()
```

## 📞 Soporte

Para preguntas o problemas:
1. Revisar `MARTINGALA_DO_README.md` (documentación completa)
2. Ejecutar tests: `python3 test_martingala_do.py`
3. Ver ejemplos: `python3 baccarat_system_integrado.py 3`

## 🎯 Siguiente Paso

**Integra en tu sistema de Baccarat:**

1. Copia los archivos a tu proyecto
2. Importa `Mode3ABCController_MartingalaDO`
3. Reemplaza el controlador en `_init_click_controller()`
4. ¡Prueba con simulaciones primero!

---

**¡A romper el casino con la Martingala Turbo Dominicana! 🇩🇴🔥💰**
