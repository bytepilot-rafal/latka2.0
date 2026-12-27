// Domownicy: jedna lista osób dla wszystkich trybów; druga wartość to model z `ludzie.json` o pasującej płci i wieku.
export const DOMOWNICY = [['Rafał', 'lu1'], ['Karolina', 'lu2'], ['Wujek Tomek', 'lu3'], ['Wujek Krzysiek', 'lu7'], ['Ciocia Agata', 'lu4'], ['Doktor Alicja', 'lu2'], ['Babcia Małgosia', 'lu6'], ['Dziadek Lesław', 'lu5'], ['Wujek Artur', 'lu1']];
/** osoby bez powtórek: nikt nie wraca, dopóki nie przewinie się cała reszta */
export function kolejka() { let L = [], ost = null; return () => { if (!L.length) { L = DOMOWNICY.slice(); for (let i = L.length - 1; i > 0; i--) { const j = Math.random() * (i + 1) | 0; [L[i], L[j]] = [L[j], L[i]]; } if (L[L.length - 1] === ost) L.unshift(L.pop()); } return ost = L.pop(); }; }
