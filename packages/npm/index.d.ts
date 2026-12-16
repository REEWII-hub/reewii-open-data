export interface Table {
  name: string;
  columns: string[];
  rows: Record<string, string | number | null>[];
  count: number;
}

export declare const version: string;

/** All dataset names in this package, sorted. */
export declare function list(): string[];

/** One table with column names and parsed rows. */
export declare function table(name: string): Table;

/** Rows of one table, optionally filtered by predicate or exact match. */
export declare function load(
  name: string,
  filter?: ((row: Record<string, string | number | null>) => boolean) | Record<string, string | number | null>
): Record<string, string | number | null>[];
