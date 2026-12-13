# Examen tercer parcial: Ingeniería de datos (FarmaBajío)

Requisitos: Linux, Docker con Docker Compose y Python 3.
Se usa MongoDB 4.4 porque funciona en procesadores sin AVX.
Cada carpeta se ejecuta por separado.

## seccion2: Recetas, validación e índices

Un solo servidor MongoDB.
- `01_coleccion.js`: crea `recetas` y rechaza las que no tengan paciente o medicamentos.
- `02_generar.py`: carga 10,000 recetas de prueba con Faker.
- `03_indice.js`: compara la búsqueda de un paciente antes y después del índice.

```bash
cd seccion2
docker compose up -d --build
python3 -m venv .venv
.venv/bin/pip install faker pymongo
docker compose exec -T mongodb mongo --quiet /scripts/01_coleccion.js
.venv/bin/python scripts/02_generar.py
docker compose exec -T mongodb mongo --quiet /scripts/03_indice.js
```

Probar la validación (debe fallar):

```bash
docker compose exec mongodb mongo farmabajio
```
```javascript
db.recetas.insertOne({ fecha: new Date(), paciente: { nombre: "Juan" } })
```

## seccion3: Replica set

Tres servidores con copias de los mismos datos: un primario (escribe) y dos secundarios.
Si el primario falla, los otros eligen uno nuevo.

```bash
cd seccion3
docker compose up -d
docker compose exec mongo1 mongo
```
```javascript
rs.initiate({ _id: "rs0", members: [
  { _id: 0, host: "mongo1:27017" },
  { _id: 1, host: "mongo2:27017" },
  { _id: 2, host: "mongo3:27017" } ]})
rs.status().members.forEach(m => print(m.name, m.stateStr))
```

- Guardar en el primario y leer en un secundario con `rs.secondaryOk()`.
- Simular una falla: `docker compose kill mongo1`
- Recuperarlo: `docker compose start mongo1` (regresa como secundario).

## seccion4: Sharding

- `shard1` y `shard2`: guardan cada uno una parte de los datos.
- `config`: guarda el mapa de dónde está cada dato.
- `mongos`: recibe las consultas y las dirige.

```bash
cd seccion4
docker compose up -d
docker compose exec config mongo --eval 'rs.initiate({_id:"cfg", configsvr:true, members:[{_id:0, host:"config:27017"}]})'
docker compose exec shard1 mongo --eval 'rs.initiate({_id:"sh1", members:[{_id:0, host:"shard1:27017"}]})'
docker compose exec shard2 mongo --eval 'rs.initiate({_id:"sh2", members:[{_id:0, host:"shard2:27017"}]})'
sleep 20
docker compose exec mongos mongo
```
```javascript
sh.addShard("sh1/shard1:27017")
sh.addShard("sh2/shard2:27017")
sh.enableSharding("farmabajio")
sh.shardCollection("farmabajio.ventas", { folio: "hashed" })
use farmabajio
const sucursales = ["Centro", "Norte", "Sur", "Oriente", "Poniente"]
let lote = []
for (let i = 1; i <= 50000; i++) {
  lote.push({ folio: "V-" + i, sucursal: sucursales[i % 5], fecha: new Date(), cliente: "Cliente " + (i % 1000), total: Math.round(Math.random() * 100000) / 100 })
  if (lote.length === 1000) { db.ventas.insertMany(lote); lote = [] }
}
db.ventas.getShardDistribution()
db.ventas.find({ folio: "V-100" }).explain().queryPlanner.winningPlan.shards.forEach(s => print(s.shardName))
db.ventas.find({ sucursal: "Norte" }).explain().queryPlanner.winningPlan.shards.forEach(s => print(s.shardName))
```

Por folio consulta un solo shard (es la shard key); por sucursal consulta los dos.

## Apagar

Dentro de cada carpeta: `docker compose down` (con `-v` borra también los volúmenes).
