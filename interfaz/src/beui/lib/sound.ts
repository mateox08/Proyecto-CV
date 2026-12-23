// Sustituye al módulo de sonido de beUI: el grupo quitó los sonidos en la v4.2.
const nada = () => {};
export function useSound(..._args: unknown[]) {
  return nada as (opciones?: unknown) => void;
}
