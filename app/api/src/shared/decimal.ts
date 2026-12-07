/**
 * Quantities and money: decimals with 4 places, never JavaScript floats (PRD section 11).
 * PostgreSQL numeric arrives from node-postgres as a string and goes straight into Dec.
 */
import { Decimal } from "decimal.js";

const D = Decimal.clone({ precision: 40, rounding: Decimal.ROUND_HALF_UP });

export type Dec = InstanceType<typeof D>;

export function dec(v: string | Dec): Dec {
  if (typeof v !== "string" && !(v instanceof D)) throw new Error("decimals are created from strings only");
  return new D(v);
}

/** String with exactly 4 decimal places, as stored in numeric(18,4). */
export function toDb(v: Dec): string {
  return v.toDecimalPlaces(4).toFixed(4);
}

/** Moving average cost after a receipt (ST-06). */
export function movingAverage(onHand: Dec, avgCost: Dec, receivedQty: Dec, unitCost: Dec): Dec {
  const total = onHand.plus(receivedQty);
  if (total.isZero()) return unitCost;
  return onHand.times(avgCost).plus(receivedQty.times(unitCost)).dividedBy(total).toDecimalPlaces(4);
}
