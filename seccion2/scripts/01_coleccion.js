db = db.getSiblingDB("farmabajio")
db.recetas.drop()
db.createCollection("recetas", { validator: { $jsonSchema: {
  required: ["paciente", "medicamentos"],
  properties: {
    paciente: { bsonType: "object" },
    medicamentos: { bsonType: "array", minItems: 1 }
  }
}}})
