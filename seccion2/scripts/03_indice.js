db = db.getSiblingDB("farmabajio")
function medir(titulo) {
  const r = db.recetas.find({ "paciente.id_paciente": "PAC-0001" }).explain("executionStats")
  const s = r.executionStats
  print("\n--- " + titulo + " ---")
  printjson(r.queryPlanner.winningPlan)
  printjson({ nReturned: s.nReturned, totalKeysExamined: s.totalKeysExamined,
              totalDocsExamined: s.totalDocsExamined, ms: s.executionTimeMillis })
}
db.recetas.dropIndexes()
medir("ANTES del índice")
db.recetas.createIndex({ "paciente.id_paciente": 1 })
medir("DESPUÉS del índice")
