import random
import pandas as pd
from datetime import datetime, timedelta
from faker import Faker

def generar_citas_excel(nombre_archivo="citas_medicas_solicitudes.xlsx", num_filas=1000):
    print(f"Generando {num_filas} solicitudes de citas médicas...")
    fake = Faker("es_ES")

    especialidades = [
        "Cardiología", "Dermatología", "Ginecología", "Neurología",
        "Oftalmología", "Ortopedia", "Pediatría", "Medicina General"
    ]

    plantillas_mensajes = [
        "Deseo solicitar la reprogramación de mi cita médica con el cardiólogo.",
        "Solicito modificar la fecha de mi consulta médica asignada por inconvenientes laborales.",
        "Requiero cancelar la cita programada e identificar la disponibilidad para la tarde.",
        "Necesito cambiar el horario de mi turno médico, de preferencia en la mañana.",
        "Por motivos personales me resulta imposible asistir a la cita asignada."
    ]

    data = []
    for _ in range(num_filas):
        id_paciente = fake.uuid4()[:8].upper()
        paciente = fake.name()
        ciudad = fake.city()
        especialidad = random.choice(especialidades)
        fecha_deseada = (datetime.now() + timedelta(days=random.randint(2, 30))).strftime("%Y-%m-%d")

        if random.random() < 0.10:
            mensaje_texto = ""
        else:
            mensaje_texto = f"{random.choice(plantillas_mensajes)} {fake.sentence(nb_words=6)}"

        data.append({
            "id_paciente": id_paciente,
            "paciente": paciente,
            "ciudad": ciudad,
            "especialidad_medica": especialidad,
            "fecha_solicitada": fecha_deseada,
            "mensaje_texto": mensaje_texto,
        })

    df = pd.DataFrame(data)
    df.to_excel(nombre_archivo, index=False, engine="openpyxl")
    print(f"¡Éxito! Archivo creado: {nombre_archivo}")

if __name__ == "__main__":
    generar_citas_excel()