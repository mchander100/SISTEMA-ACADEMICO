import os
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

total_estudiantes = 0
aprobados = 0
reprobados = 0
continuar = "S"
estudiantes = []
pendiente_recuperacion = None
error_mensaje = None


@app.route("/", methods=["GET", "POST"])
def index():
    global total_estudiantes, aprobados, reprobados, continuar, estudiantes, pendiente_recuperacion, error_mensaje

    if request.method == "POST":
        accion = request.form.get("accion", "")

        if accion == "reiniciar":
            total_estudiantes = 0
            aprobados = 0
            reprobados = 0
            continuar = "S"
            estudiantes = []
            pendiente_recuperacion = None
            error_mensaje = None
            return redirect(url_for("index"))

        if accion == "agregar_otro":
            continuar = "S"
            pendiente_recuperacion = None
            error_mensaje = None
            return redirect(url_for("index"))

        if accion == "finalizar":
            continuar = "N"
            pendiente_recuperacion = None
            error_mensaje = None
            return redirect(url_for("index"))

        if accion == "guardar_recuperacion":
            if pendiente_recuperacion is not None:
                try:
                    nota_recuperacion = float(request.form.get("nota_recuperacion", ""))
                except ValueError:
                    error_mensaje = "Ingrese una nota de recuperación válida."
                    return redirect(url_for("index"))

                promedio_ciclo = pendiente_recuperacion["promedio_ciclo"]
                promedio_recuperacion = (promedio_ciclo + nota_recuperacion) / 2

                if promedio_recuperacion >= 7:
                    mensaje = "El estudiante aprueba con el examen de recuperación"
                    aprobados += 1
                else:
                    mensaje = "El estudiante reprueba por notas con examen de recuperación"
                    reprobados += 1

                estudiantes.append({
                    "nombre_apellido": pendiente_recuperacion["nombre_apellido"],
                    "nota_medio_ciclo": pendiente_recuperacion["nota_medio_ciclo"],
                    "nota_fin_ciclo": pendiente_recuperacion["nota_fin_ciclo"],
                    "puntaje_asistencia": pendiente_recuperacion["puntaje_asistencia"],
                    "promedio_ciclo": promedio_ciclo,
                    "nota_recuperacion": nota_recuperacion,
                    "promedio_recuperacion": promedio_recuperacion,
                    "mensaje": mensaje,
                })

                pendiente_recuperacion = None
                continuar = "N"
                error_mensaje = None
            return redirect(url_for("index"))

        if accion == "evaluar":
            if continuar not in ("S", "s"):
                error_mensaje = 'La opción continuar no es "S" ni "s". Pulse "Agregar otro estudiante" para continuar.'
                return redirect(url_for("index"))

            nombre_apellido = request.form.get("nombre_apellido", "").strip()
            try:
                nota_medio_ciclo = float(request.form.get("nota_medio_ciclo", ""))
                nota_fin_ciclo = float(request.form.get("nota_fin_ciclo", ""))
                puntaje_asistencia = float(request.form.get("puntaje_asistencia", ""))
            except ValueError:
                error_mensaje = "Ingrese valores numéricos válidos en las notas y el puntaje de asistencia."
                return redirect(url_for("index"))

            total_estudiantes += 1

            if puntaje_asistencia < 75:
                mensaje = "El estudiante reprueba por falta"
                reprobados += 1
                estudiantes.append({
                    "nombre_apellido": nombre_apellido,
                    "nota_medio_ciclo": nota_medio_ciclo,
                    "nota_fin_ciclo": nota_fin_ciclo,
                    "puntaje_asistencia": puntaje_asistencia,
                    "promedio_ciclo": None,
                    "nota_recuperacion": None,
                    "promedio_recuperacion": None,
                    "mensaje": mensaje,
                })
                continuar = "N"
            else:
                promedio_ciclo = (nota_medio_ciclo + nota_fin_ciclo) / 2

                if promedio_ciclo < 4:
                    mensaje = "El estudiante reprueba por notas"
                    reprobados += 1
                    estudiantes.append({
                        "nombre_apellido": nombre_apellido,
                        "nota_medio_ciclo": nota_medio_ciclo,
                        "nota_fin_ciclo": nota_fin_ciclo,
                        "puntaje_asistencia": puntaje_asistencia,
                        "promedio_ciclo": promedio_ciclo,
                        "nota_recuperacion": None,
                        "promedio_recuperacion": None,
                        "mensaje": mensaje,
                    })
                    continuar = "N"
                else:
                    if promedio_ciclo >= 7:
                        mensaje = "El estudiante aprueba con nota de medio ciclo y fin de ciclo"
                        aprobados += 1
                        estudiantes.append({
                            "nombre_apellido": nombre_apellido,
                            "nota_medio_ciclo": nota_medio_ciclo,
                            "nota_fin_ciclo": nota_fin_ciclo,
                            "puntaje_asistencia": puntaje_asistencia,
                            "promedio_ciclo": promedio_ciclo,
                            "nota_recuperacion": None,
                            "promedio_recuperacion": None,
                            "mensaje": mensaje,
                        })
                        continuar = "N"
                    else:
                        pendiente_recuperacion = {
                            "nombre_apellido": nombre_apellido,
                            "nota_medio_ciclo": nota_medio_ciclo,
                            "nota_fin_ciclo": nota_fin_ciclo,
                            "puntaje_asistencia": puntaje_asistencia,
                            "promedio_ciclo": promedio_ciclo,
                            "mensaje": "El estudiante debe dar la prueba de recuperación",
                        }

            error_mensaje = None
            return redirect(url_for("index"))

    error_actual = error_mensaje
    error_mensaje = None

    return render_template(
        "index.html",
        total_estudiantes=total_estudiantes,
        aprobados=aprobados,
        reprobados=reprobados,
        continuar=continuar,
        estudiantes=estudiantes,
        pendiente_recuperacion=pendiente_recuperacion,
        error=error_actual,
    )


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
