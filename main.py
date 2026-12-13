import database as db
import scraper as scp
import test

import concurrent.futures as cf


def scrape_and_save(regions):
    tara_input = input("Introdu numele unei tari: ").strip()
    regions_lower = {k.lower(): k for k in regions.keys()}

    if tara_input.lower() not in regions_lower:
        print(f"Tara '{tara_input}' nu a fost gasita. Foloseste optiunea 5 pentru lista tarilor.")
        return None

    tara = regions_lower[tara_input.lower()]
    extension = regions[tara]

    try:
        servere = int(input("Cate servere adaugam? ").strip())
    except ValueError:
        print("Te rog introdu un numar intreg valid.")
        return None

    if servere <= 0:
        print("Numarul de servere trebuie sa fie mai mare decat 0.")
        return None

    try:
        ips = scp.get_ips(servere, extension)
    except Exception as e:
        print(f"Error: {e}")
        return None

    if not ips:
        print(f"Nu au fost gasite servere IPv4 pentru {tara}.")
        return None

    for ip in ips:
        db.add_server(ip, tara, is_reference=False)
    print(f"{len(ips)} servere din {tara} au fost adaugate in baza de date.")


def run_benchmark(is_reference=False):
    servers = db.get_all_servers(is_reference=is_reference) # lista de dictionare
    if not servers:
        if is_reference==True:
            print("Nu exista servere de referinta in baza de date.")
        elif is_reference==False :
            print("Nu exista servere adaugate din scraping. Foloseste optiunea 1 mai intai.")
        else:
            print('Nu exista servere in baza de date')

        return None

    tip = "servere de referinta" if is_reference else "servere din scraping"
    print(f"\nPornire benchmark pe {len(servers)} {tip}...")

    with cf.ThreadPoolExecutor(max_workers=10) as executor:

        futures={}
        for i in range(len(servers)):
            x=executor.submit(test.all_check,servers[i]['ip'])
            print(f"[{i + 1}/{len(servers)}] Testare {servers[i]['ip']} ({servers[i]['region']})...")
            futures[x]=servers[i]

        for i in cf.as_completed(futures):
            try:
                result=i.result()
                server=futures[i]
                db.add_test_result(server['id_server'], *result)
            except Exception as e :
                print(f'Error:{e}')

    print("Benchmark finalizat!")


def show_result():
    filtru = input("Regiune (Enter pentru toate, sau 'ref' doar pentru serverele de referinta): ").strip()
    if filtru == "":
        results = db.get_results_with_servers()
    elif filtru.lower() == "ref":
        results = db.get_results_with_servers(only_reference=True)
    else:
        results = db.get_results_with_servers(region=filtru)

    if not results:
        print("Nu sunt rezultate.")
        return None

    header = (
        f"{'ID':<4} | {'IP':<15} | {'Regiune':<15} | {'Ref':<3} | {'Testat la (UTC)':<19} | "
        f"{'Online':<6} | {'Lat(ms)':<7} | {'Jit(ms)':<7} | {'MaxJit':<7} | "
        f"{'AdBlk':<5} | {'Hijack':<6} | {'DNSSEC':<6} | {'TCP53':<5}"
    )
    print("\n" + header)
    print("-" * len(header))

    for r in results:
        regiune = r["region"][:15]
        ref = "Da" if r["is_reference"] else "Nu"
        online = "Da" if r["is_online"] else "Nu"
        latency = f"{r['avg_latency_ms']:.2f}" if r["avg_latency_ms"] is not None else "-"
        jitter = f"{r['avg_jitter_ms']:.2f}" if r["avg_jitter_ms"] is not None else "-"
        max_jitter = f"{r['max_jitter_ms']:.2f}" if r["max_jitter_ms"] is not None else "-"
        ad_block = "-" if r["ad_block"] is None else ("Da" if r["ad_block"] else "Nu")
        hijack = "-" if r["hijack"] is None else ("Da" if r["hijack"] else "Nu")
        dnssec = "-" if r["dnssec_valid"] is None else ("Da" if r["dnssec_valid"] else "Nu")
        tcp = "-" if r["tcp_port_53"] is None else ("Da" if r["tcp_port_53"] else "Nu")

        print(
            f"{r['id_test']:<4} | {r['ip']:<15} | {regiune:<15} | {ref:<3} | {r['tested_at']:<19} | "
            f"{online:<6} | {latency:<7} | {jitter:<7} | {max_jitter:<7} | "
            f"{ad_block:<5} | {hijack:<6} | {dnssec:<6} | {tcp:<5}"
        )


if __name__ == "__main__":
    db.init_db()

    try:
        regions = scp.get_regions()
    except Exception as e:
        print(f"Error: {e}")
        regions = {}

    while True:
        print("\n=== DNS Audit Tool ===")
        print("1. Adauga servere DNS (scrape dupa tara)")
        print("2. Ruleaza benchmark pe serverele adaugate")
        print("3. Ruleaza benchmark pe serverele de referinta")
        print("4. Afiseaza rezultate din baza de date")
        print("5. Vezi tarile disponibile")
        print("0. Iesire")

        optiune = input("Alege o optiune: ").strip()

        if optiune == "1":
            if not regions:
                print("Lista de tari nu a putut fi incarcata.")
            else:
                scrape_and_save(regions)
        elif optiune == "2":
            run_benchmark(is_reference=False)
        elif optiune == "3":
            run_benchmark(is_reference=True)
        elif optiune == "4":
            show_result()
        elif optiune == "5":
            if not regions:
                print("Lista de tari nu este disponibila.")
            else:
                print(", ".join(sorted(regions.keys())))
        elif optiune == "0":
            break
        else:
            print("Optiune invalida. Incearca din nou.")


