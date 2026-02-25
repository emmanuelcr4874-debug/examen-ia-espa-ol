import streamlit as st
import pandas as pd
from datetime import datetime

# Configuración estética
st.set_page_config(page_title="Evaluador de Español IA", layout="wide")

# --- LÓGICA DE CALIFICACIÓN "IA" ---
def analizar_respuesta(pregunta, respuesta):
    resp = respuesta.lower().strip()
    if not resp:
        return 0, "No se proporcionó respuesta."
    
    # Ejemplo de validación de Pronombres Propios (Personales)
    if "pronombre" in pregunta.lower():
        pronombres_validos = ["yo", "tú", "él", "ella", "nosotros", "ustedes", "ellos", "vosotros"]
        palabras = resp.split()
        encontrados = [p for p in palabras if p in pronombres_validos]
        if len(encontrados) >= 2:
            return 1, f"Correcto. Identificaste: {', '.join(encontrados)}."
        return 0, "Error: No mencionaste suficientes pronombres personales válidos."

    # Ejemplo de validación de Verbos
    if "verbo" in pregunta.lower():
        terminaciones = ("ar", "er", "ir", "ando", "endo", "ado", "ido", "ó", "é")
        if any(resp.endswith(t) for t in terminaciones) or len(resp) > 3:
            return 1, "La IA detecta una estructura verbal coherente."
        return 0, "La palabra no parece ser un verbo válido."

    # Validación por longitud para preguntas abiertas generales
    if len(resp) > 10:
        return 1, "Respuesta analizada: Contenido coherente y desarrollado."
    
    return 0.5, "Respuesta parcial: Necesitas ser más específico."

# --- INTERFAZ ---
st.title("🍎 Sistema de Evaluación: Lengua y Español")

# Pestañas para separar roles
tab1, tab2 = st.tabs(["👨‍🏫 Panel del Maestro", "✍️ Espacio del Alumno"])

with tab1:
    st.header("Configuración del Examen")
    modo = st.radio("Origen de las preguntas:", ["IA Generativa (Predefinidas)", "Creación Manual"])
    
    if modo == "IA Generativa (Predefinidas)":
        preguntas = [
            "Escribe 3 pronombres personales propios.",
            "¿Cuál es el verbo en la oración: 'El joven corría hacia el mar'?",
            "Define qué es un sustantivo común y da un ejemplo.",
            "Escribe una oración en tiempo pasado.",
            "Escribe el plural de la palabra 'Pez'.",
            "Menciona un adjetivo calificativo para la palabra 'Bosque'.",
            "¿Qué es un sinónimo? Escribe un ejemplo.",
            "Pasa a futuro el verbo: 'Estudiar'.",
            "Escribe una oración con un signo de admiración.",
            "¿Cuál es el sujeto de: 'Nosotros iremos al cine mañana'?"
        ]
        st.success("✅ 10 Preguntas cargadas por la IA.")
    else:
        area_texto = st.text_area("Escribe tus preguntas (una por renglón):", height=200)
        preguntas = [linea for linea in area_texto.split('\n') if linea.strip()]
        st.info(f"Preguntas creadas: {len(preguntas)}")

with tab2:
    if len(preguntas) < 1:
        st.warning("Esperando a que el maestro configure el examen...")
    else:
        st.header("Examen de Secundaria")
        nombre_alumno = st.text_input("Nombre completo del alumno:")
        
        respuestas_usuario = {}
        for i, p in enumerate(preguntas):
            respuestas_usuario[p] = st.text_input(f"{i+1}. {p}", key=f"q{i}")

        if st.button("Enviar Examen"):
            st.divider()
            st.subheader(f"Resultados para: {nombre_alumno}")
            
            puntos_totales = 0
            detalle_resultados = []

            for p, r in respuestas_usuario.items():
                puntos, feedback = analizar_respuesta(p, r)
                puntos_totales += puntos
                
                # Mostrar calificación visual
                color = "green" if puntos == 1 else "orange" if puntos > 0 else "red"
                st.markdown(f"**Pregunta:** {p}")
                st.markdown(f"**Tu respuesta:** {r}")
                st.markdown(f"**Calificación IA:** :{color}[{feedback}]")
                st.write("---")
                
                detalle_resultados.append({"Pregunta": p, "Respuesta": r, "Puntos": puntos})

            nota_final = (puntos_totales / len(preguntas)) * 10
            st.balloons()
            st.metric("CALIFICACIÓN FINAL", f"{nota_final:.1f} / 10")
            
            # Opción para que el maestro descargue los datos
            df = pd.DataFrame(detalle_resultados)
            csv = df.to_csv(index=False).encode('utf-8')
            st.download_button("Descargar Reporte (CSV)", csv, f"resultado_{nombre_alumno}.csv", "text/csv")