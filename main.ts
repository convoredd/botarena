// Deterministic BotArena sealed-bid bidding strategy.
//
// How it chooses a bid: capacity is the scarce resource (24 units for
// 30 orders averaging ~3 units), so the bid is cost (3 points per unit)
// plus a scarcity margin. The margin grows when remaining capacity is
// low relative to orders left and with the order's value density
// (ceiling per unit), shrinks in the endgame so capacity is not
// stranded, and adds a small premium for oversized orders. The result
// is rounded up to a whole number of points and clamped to
// (cost, ceiling]; where no valid bid exists it passes. Same moment
// in, same answer out.
import * as fs from "fs";

const inputDir = process.env.MAKEFUN_INPUT_DIR || "/input";
const outputDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const name = fs.readdirSync(inputDir).find((x) => x.endsWith(".in"));
const lines = fs.readFileSync(inputDir + "/" + name, "utf8").trim().split("\n");
const n = parseInt(lines[0], 10);
const answers: string[] = [];

for (let i = 1; i <= n; i++) {
  const [order, size, ceiling, capacity] = lines[i].split(" ").map(Number);
  const cost = 3 * size;
  if (capacity < size || ceiling <= cost) {
    answers.push("pass");
    continue;
  }
  const ordersLeft = 31 - order;
  const capPerOrder = capacity / Math.max(ordersLeft, 1);
  const scarcity = Math.max(0, 1.5 - capPerOrder);
  const density = ceiling / size;
  const endgame = ordersLeft <= 4 ? 1 : 0;
  // Coefficients tuned in local simulation against fixed-margin opponents
  // (5%-100%): capacity is scarce enough that a healthy base margin beats
  // undercutting, because winning cheap orders strands capacity.
  let marginRate = 0.4 + 0.4 * scarcity + 0.03 * Math.max(0, density - 4);
  marginRate -= 0.1 * endgame;
  if (size >= 4) marginRate += 0.05;
  marginRate = Math.min(Math.max(marginRate, 0.02), 0.85);
  const bid = Math.min(Math.max(Math.ceil(cost * (1 + marginRate)), cost + 1), ceiling);
  answers.push(String(bid));
}

fs.writeFileSync(outputDir + "/" + name.slice(0, -2) + "out", answers.join("\n") + "\n");
