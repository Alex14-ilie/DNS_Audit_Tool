from bs4 import BeautifulSoup as bs
import requests

def get_ips(number: int,extension:str)-> list :

    ip_list=[]
    r=requests.get('https://public-dns.info'+extension,headers={'Accept':'text/html'},timeout=10)
    if r.status_code == 200 :

        soup = bs(r.content, 'html.parser')
        section=soup.find('tbody')

        if section is None:  # verificare pagina fara servere listate
            return []

        server_list=section.find_all('tr')

        for i in range(len(server_list)):
            if len(ip_list)==number:
                break
            subsection=server_list[i].find('td')
            ip=subsection.get_text(separator=" ", strip=True).split()[0]
            if ':' in ip: # filtrare ipv6
                continue
            ip_list.append(ip)

        return ip_list
    else:
        raise Exception(f'Error while retrieving IPs , ERROR CODE : {r.status_code}')

def get_regions()-> dict :
    """
    dictionar={tara : extensie link}
    """
    regions_dict={}
    r=requests.get('https://public-dns.info',headers={'Accept':'text/html'},timeout=10)
    if r.status_code == 200:

        soup = bs(r.content, 'html.parser')

        section=soup.find('ul',class_='countries')

        country_list=section.find_all('a')
        for country in country_list:
             regions_dict[country.string]=country.get('href')
        return regions_dict
    else:
        raise Exception(f'Error at region scraping , ERROR CODE : {r.status_code}')

# --test functions output--
# print(get_regions())
# print(get_ips(10,'/nameserver/pf.html'))