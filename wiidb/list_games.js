const fs = require("node:fs");
const path = require("node:path");

const gamesPath = path.join(__dirname, "games.json");
const games = JSON.parse(fs.readFileSync(gamesPath, "utf8"));

if (!Array.isArray(games)) {
  throw new TypeError(`${gamesPath} must contain an array of games`);
}

for (const [index, game] of games.entries()) {
  if (typeof game?.id !== "string" || typeof game["@name"] !== "string") {
    throw new TypeError(`Game at index ${index} must have string "id" and "@name" fields`);
  }

  console.log(`${game.id}\t${game.type}\t ${game["@name"]}`);
}
