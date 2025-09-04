// exécuté automatiquement au 1er démarrage par l'image mongo
const dbName = process.env.MONGO_DB || "ma_base";
const collName = process.env.MONGO_COLLECTION || "ma_collection";
const appUser = process.env.APP_USER || "app_user";
const appPwd  = process.env.APP_PWD  || "app_pwd";

db = db.getSiblingDB(dbName);

db.createUser({
  user: appUser,
  pwd: appPwd,
  roles: [{ role: "readWrite", db: dbName }]
});

// Création optionnelle d'une collection vide.
// Pas obligatoire: Mongo crée la collection à la 1re insertion.
db.createCollection(collName);
