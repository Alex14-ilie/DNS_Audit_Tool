from dns import resolver, message, query, flags ,rcode,exception # dnspython e numele pachetului
import random

def latency_jitter(ip : str) -> list:
    domains = [
        "google.com",
        "youtube.com",
        "wikipedia.org",
        "cloudflare.com",
        "microsoft.com",
        "yahoo.com",
    ]

    r = resolver.Resolver(configure=False) # sa nu ia vreo setare preconfigurata de la OS
    r.nameservers=[ip]
    r.timeout= 1.5 # secunde
    r.lifetime=1.5 # doar o incercare
    consecutive_fails=0

    for i in range(2): # luam rezultatele doar de pe tura 2 sa ne asiguram ca populam cache-ul
        latency_list = []
        for domain in domains:
            try:
                answer=r.resolve(domain,'A') # daca retuneaza NOERROR si exista macar un record de acest tip abia atunci se initializeaza answer
                latency_list.append(answer.response.time*1000) # ms -> round trip time
                consecutive_fails=0
            except Exception as e:
                consecutive_fails+=1
                print(f'An exception occured while resolving: {domain} --> ERROR: {e}')
                if consecutive_fails==3: # serverul e considerat unreliable
                    return [None,None,None]

    latency=0
    for i in latency_list:
        latency+=i
    latency=latency/len(latency_list)

    jitter=0
    max_jitter=0
    for i in range(1,len(latency_list)):
        jitter+=abs(latency_list[i]-latency_list[i-1])
        if abs(latency_list[i]-latency_list[i-1]) > max_jitter:
            max_jitter=abs(latency_list[i]-latency_list[i-1])
    jitter=jitter/(len(latency_list)-1)

    return [round(latency,2),round(jitter,2),round(max_jitter,2)] # toate in ms

def ad_block_check(ip : str) -> bool | None:
    ad_domains = [
        "static.criteo.net",
        #"googleadservices.com",
        'ad.doubleclick.net',
        "pagead2.googlesyndication.com",
    ]

    r = resolver.Resolver(configure=False)
    r.nameservers = [ip]
    r.timeout = 1.2
    r.lifetime = 2.5 # 2 incercari
    for domain in ad_domains:
        try:
            answer=r.resolve(domain,'A')
            sw=1
            if answer[0].to_text()=='0.0.0.0' or answer[0].to_text().split('.')[0]=='127':
                sw=0
            if sw==1:
                return False
        except resolver.NXDOMAIN,resolver.NoAnswer:
            continue
        except resolver.NoNameservers as e:
            if 'REFUSED' in str(e):
                continue  # blocat prin REFUSED
            print(f'Error while resolving {domain}: {e}')
            return None
        except Exception :
                print(f'An exception occured while resolving: {domain}')
                return None # unknown
    return True

def hijack_check(ip : str) -> bool | None:
    r = resolver.Resolver(configure=False)
    r.nameservers = [ip]
    r.timeout=1.5
    r.lifetime = 3.1
    try:
        r.resolve(f'noexist-{random.randrange(10**10,10**11)}.com', "A")
        return True
    except resolver.NXDOMAIN:
        return False
    except Exception:
        return None # no information


def dnssec_check(ip : str) -> bool | None:
# conventia e ca eroare returnata la un DNSSEC invalid sa fie SERVFAIL

    q = message.make_query("cloudflare.com", "A", want_dnssec=True)
    try:
        (r,_) = query.udp_with_fallback(q, ip, timeout=1.5) # nu face retry automat,_ spune daca a folosit tcp ca fallback
        if rcode.to_text(r.rcode())=='NOERROR' and 'AD' in flags.to_text(r.flags).split():
            q = message.make_query("dnssec-failed.org", "A", want_dnssec=True)
            (r,_) = query.udp_with_fallback(q, ip, timeout=2.5)
            if r.rcode() == rcode.SERVFAIL :
                return True
            elif r.rcode() == rcode.NOERROR :
                return False
            else:
                return None

        elif rcode.to_text(r.rcode())=='NOERROR' and 'AD' not in flags.to_text(r.flags).split():
            return False
        else:
            return None
    except Exception as e:
        print(f'Unknown exception during DNSSEC : {e}')
        return None

def tcp_check(ip : str) -> bool | None:
    domain='google.com'
    r=resolver.Resolver(configure=False)
    r.nameservers=[ip]
    r.timeout=1.5
    r.lifetime=1.5
    try :
        r.resolve(domain,'A',tcp=True)
        return True
    except exception.DNSException:
        return False
    except Exception:
        return None


def all_check(ip : str) -> list:
    [latency,jitter,max_jitter]=latency_jitter(ip)
    if [latency,jitter,max_jitter]!=[None,None,None]:
        ad_block=ad_block_check(ip)
        hijack=hijack_check(ip)
        dnssec=dnssec_check(ip)
        tcp=tcp_check(ip)
        return [True,latency,jitter,max_jitter,ad_block,hijack,dnssec,tcp]
    else:
         return [False,None,None,None,None,None,None,None]


# print(latency_jitter('1.1.1.1'))
# print(ad_block_check('94.140.15.15')) #AdGuard DNS IP