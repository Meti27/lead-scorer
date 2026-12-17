"""What the search form offers: countries with suggested cities, and niches.

A niche has the project's category code (what the model understands), the words to search
on Google Maps, and the OpenStreetMap tags. Any city can be typed; these are suggestions.
"""

COUNTRIES = {
    "MK": ("North Macedonia", ["Skopje", "Tetovo", "Gostivar", "Ohrid", "Bitola", "Kumanovo", "Struga", "Prilep",
                               "Shtip", "Strumica", "Veles", "Kavadarci"]),
    "XK": ("Kosovo", ["Pristina", "Prizren", "Peja", "Gjakova", "Ferizaj", "Gjilan", "Mitrovica"]),
    "AL": ("Albania", ["Tirana", "Durres", "Vlore", "Shkoder", "Elbasan", "Korce", "Sarande"]),
    "RS": ("Serbia", ["Belgrade", "Novi Sad", "Nis", "Kragujevac", "Subotica"]),
    "ME": ("Montenegro", ["Podgorica", "Budva", "Bar", "Niksic", "Kotor"]),
    "BA": ("Bosnia and Herzegovina", ["Sarajevo", "Banja Luka", "Mostar", "Tuzla", "Zenica"]),
    "HR": ("Croatia", ["Zagreb", "Split", "Rijeka", "Zadar", "Osijek"]),
    "SI": ("Slovenia", ["Ljubljana", "Maribor", "Celje", "Koper"]),
    "BG": ("Bulgaria", ["Sofia", "Plovdiv", "Varna", "Burgas"]),
    "GR": ("Greece", ["Athens", "Thessaloniki", "Patras", "Larissa"]),
    "DE": ("Germany", ["Berlin", "Hamburg", "Munich", "Cologne", "Frankfurt", "Stuttgart"]),
    "AT": ("Austria", ["Vienna", "Graz", "Linz", "Salzburg", "Innsbruck"]),
    "CH": ("Switzerland", ["Zurich", "Geneva", "Basel", "Bern", "Lucerne"]),
    "IT": ("Italy", ["Rome", "Milan", "Naples", "Turin", "Bologna"]),
    "ES": ("Spain", ["Madrid", "Barcelona", "Valencia", "Seville", "Malaga"]),
    "PT": ("Portugal", ["Lisbon", "Porto", "Braga", "Coimbra", "Faro"]),
    "FR": ("France", ["Paris", "Lyon", "Marseille", "Toulouse", "Nice"]),
    "NL": ("Netherlands", ["Amsterdam", "Rotterdam", "Utrecht", "Eindhoven"]),
    "BE": ("Belgium", ["Brussels", "Antwerp", "Ghent", "Bruges"]),
    "GB": ("United Kingdom", ["London", "Manchester", "Birmingham", "Leeds", "Glasgow"]),
    "IE": ("Ireland", ["Dublin", "Cork", "Galway", "Limerick"]),
    "SE": ("Sweden", ["Stockholm", "Gothenburg", "Malmo"]),
    "DK": ("Denmark", ["Copenhagen", "Aarhus", "Odense", "Aalborg"]),
    "NO": ("Norway", ["Oslo", "Bergen", "Trondheim", "Stavanger"]),
    "FI": ("Finland", ["Helsinki", "Tampere", "Turku", "Oulu"]),
    "PL": ("Poland", ["Warsaw", "Krakow", "Gdansk", "Wroclaw", "Poznan"]),
    "CZ": ("Czech Republic", ["Prague", "Brno", "Ostrava", "Plzen"]),
    "HU": ("Hungary", ["Budapest", "Debrecen", "Miskolc"]),
    "RO": ("Romania", ["Bucharest", "Cluj-Napoca", "Constanta"]),
    "US": ("United States", ["New York", "Chicago", "Houston", "Miami", "Austin"]),
}

# id: (label, category code for the model, Maps search words, [(OSM key, value regex)])
NICHES = {
    "restaurant": ("Restaurants", "restaurant", "restaurant", [("amenity", "restaurant|fast_food")]),
    "cafe": ("Cafes", "cafe", "cafe", [("amenity", "cafe")]),
    "bar": ("Bars", "bar", "bar", [("amenity", "bar|pub")]),
    "bakery": ("Bakeries", "bakery", "bakery", [("shop", "bakery|pastry")]),
    "hotel": ("Hotels", "hotel", "hotel", [("tourism", "hotel|guest_house|motel")]),
    "dentist": ("Dentists", "dentist", "dentist", [("amenity", "dentist")]),
    "clinic": ("Clinics", "clinic", "medical clinic", [("amenity", "clinic|doctors")]),
    "salon": ("Hair and beauty salons", "salon", "beauty salon", [("shop", "hairdresser|beauty")]),
    "barber": ("Barbers", "barber", "barber shop", [("shop", "hairdresser")]),
    "gym": ("Gyms", "gym", "gym", [("leisure", "fitness_centre")]),
    "car_service": ("Car services", "car_service", "car repair", [("shop", "car_repair|tyres")]),
    "shop": ("Shops", "shop", "shop", [("shop", "clothes|furniture|florist|shoes|jewelry|electronics")]),
    "trades": ("Trades", "trades", "plumber electrician carpenter",
               [("craft", "plumber|electrician|carpenter|painter|roofer|hvac")]),
    "lawyer": ("Lawyers", "other", "lawyer", [("office", "lawyer")]),
    "accountant": ("Accountants", "other", "accountant", [("office", "accountant")]),
    "real_estate": ("Real estate agencies", "other", "real estate agency", [("office", "estate_agent")]),
    "vet": ("Vets", "other", "veterinarian", [("amenity", "veterinary")]),
}
