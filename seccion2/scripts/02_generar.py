import random
from faker import Faker
from pymongo import MongoClient

fake = Faker("es_MX")
Faker.seed(1)
random.seed(1)
db = MongoClient("mongodb://127.0.0.1:27017")["farmabajio"]

CASOS = [
    (["fiebre", "dolor de cabeza"], "Paracetamol", "500 mg", "cada 8 h", "3 días", 10),
    (["dolor muscular", "inflamación"], "Ibuprofeno", "400 mg", "cada 8 h", "5 días", 15),
    (["estornudos", "comezón"], "Loratadina", "10 mg", "cada 24 h", "7 días", 7),
    (["acidez", "dolor estomacal"], "Omeprazol", "20 mg", "cada 24 h", "14 días", 14),
]

def persona():
    return {"nombre": fake.first_name(), "apellidos": f"{fake.last_name()} {fake.last_name()}"}

doctores = [{"id_doctor": f"DOC-{i:02}", **persona(), "num_cedula": fake.numerify("#######")}
            for i in range(1, 31)]
sucursales = [{"id_sucursal": f"SUC-{i:02}", "nombre": fake.city()} for i in range(1, 11)]
pacientes = [{"id_paciente": f"PAC-{i:04}", **persona(),
              "edad": random.randint(18, 85), "peso": random.randint(48, 110),
              "alergias": random.choice([[], [], ["penicilina"], ["sulfas"]]),
              "reacciones": []}
             for i in range(1, 501)]

lote = []
for i in range(10000):
    sintomas, nombre, dosis, frecuencia, duracion, cantidad = random.choice(CASOS)
    lote.append({
        "fecha": fake.date_time_between(start_date="-2y"),
        "sucursal": random.choice(sucursales),
        "doctor": random.choice(doctores),
        "paciente": pacientes[i % 500],
        "sintomas": sintomas,
        "descripcion": "Sin automedicación",
        "medicamentos": [{"id_medicamento": f"MED-{nombre[:3].upper()}", "nombre": nombre,
                          "dosis": dosis, "frecuencia": frecuencia,
                          "duracion": duracion, "cantidad": cantidad}],
    })

db.recetas.insert_many(lote)
print("Total de recetas:", db.recetas.count_documents({}))
