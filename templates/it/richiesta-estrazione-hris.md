# Specifica dell'estrazione HRIS per il piano della forza lavoro

**A:** responsabile dati HRIS / payroll · **Da:** people analytics · **Entro:** [data, 10 settimane prima del budget]

Il piano stima quante delle persone di oggi saranno ancora in azienda fra tre anni, cella per cella (paese, funzione,
livello). Servono una riga per ogni persona in forza in qualsiasi momento della finestra storica, e nient'altro.

## Finestra e formato

- **Data di riferimento:** [ultimo giorno del mese chiuso]. **Storico:** almeno 12 mesi precedenti; 36 se
  disponibili (tre anni permettono di verificare la regola su più semestri, non su uno solo).
- CSV, UTF-8, una riga per persona, date ISO (AAAA-MM-GG). Inviare con il file il suo SHA-256: il modello rifiuta un
  file il cui checksum cambia senza preavviso.

## Campi

| Campo | Esempio | Perché serve al modello |
|---|---|---|
| `employee_id` | pseudonimizzato, es. E04217 | Seguire la persona nella finestra; non la matricola né il nome |
| `country` | IT | Cella; regole di costo; età pensionabile |
| `department` | Customer Service | Cella |
| `job_level` | L3 | Cella; scala delle promozioni |
| `hire_date` | 2023-04-03 | Anzianità: chi è appena entrato esce più spesso |
| `exit_date` | 2026-02-28, vuoto se in forza | Uscite: il cuore dell'offerta interna |
| `exit_type` | dimissioni / licenziamento / pensione / fine contratto | Distinguere ciò che il piano stima da ciò che l'azienda decide |
| `promotion_dates` | 2024-07-01;2025-07-01 | Promozioni; in mancanza, mesi dall'ultima promozione |
| `birth_year` | 1971 | Età pensionabile di legge |
| `sex` | F, come registrato ai fini pensionistici | Solo dove l'età pensionabile dipende dal sesso (Polonia); altrimenti omettere |
| `site` | Milano | Spostamenti tra sedi; senza, ogni paese conta come una sede sola |
| `annual_base_pay_eur` | 41.500 | Media di cella per il costo; si può inviare già aggregata per cella |
| `contract_type`, `contract_end` | determinato, 2027-06-30 | Le scadenze dei contratti a termine si pianificano, non si stimano |

## Non necessari: non inviare

Nomi, indirizzi, codici fiscali, motivazioni di uscita in testo libero, valutazioni della performance, dati sanitari
o di assenza. Il piano lavora per celle; la minimizzazione dei dati è un principio del GDPR (art. 5, par. 1, lett. c),
e un'estrazione più ristretta si approva prima.

## Con lo strumento nel browser

Lo [strumento per il piano](https://d0m3n1c0x.github.io/strategic-workforce-plan/tool/?lang=it) legge lo stesso file; è
obbligatorio solo `department`, e chi è uscito resta nel file con la sua `exit_date`. Con due anni di uscite la prova sul
passato si fa su dodici mesi invece che su sei.

## Controlli alla ricezione

- [ ] L'organico alla data di riferimento coincide con il report HRIS della stessa data (±0)
- [ ] Ogni `exit_date` è successiva a `hire_date`; nessuna uscita dopo la data di riferimento
- [ ] Ogni livello esiste nella scala della funzione
- [ ] Le uscite nella finestra coincidono con il report di turnover degli stessi mesi
- [ ] Checksum registrato nel log di esecuzione del piano

**Approvato da:** responsabile HRIS ______ · Data protection ______ · Data ______
