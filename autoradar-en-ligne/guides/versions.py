"""Toutes les versions, voiture par voiture : (moteur de guides/moteurs.py, nom affiché, puissance, énergie, de, à, options).

Énergie : E essence, D diesel, H hybride, L électrique, B boîte de vitesses. Années : production ou vente du moteur (à = None : toujours en vente).
Options : top=True (la version à viser), dit="…" (phrase propre à cette voiture), avis="…", points=[…], src=[…], preuve="…".
Génération : `dates` = sources où années et puissances ont été relues ligne par ligne le 02/01/2027.
Règles contrôlées par generer.py : « à éviter » = deux sources distinctes ; « à viser » = bon choix recoupé (pas seulement des avis de propriétaires).
"""
E, D, H, L, B = "E", "D", "H", "L", "B"


def v(cle, nom, ch, energie, de, a=None, **o):
    return dict(cle=cle, nom=nom, ch=ch, energie=energie, de=de, a=a, **o)


def g(nom, de, a, photo, dates, lignes):
    return dict(nom=nom, de=de, a=a, photo=photo, dates=dates, lignes=lignes)


OCTAVIA_150 = "Caradisiac la classe parmi les familiales « sans souci »."

VERSIONS = {
    "audi-a3": [
        g("A3 de 3e génération (8V)", 2012, 2020, "a3-3", ["w-a3-3"], [
            v("vw-ea211", "1.4 TFSI", "140 ou 150 ch", E, 2013, 2017, top=True, dit="L'essence conseillée par Caradisiac, à préférer en boîte manuelle.", src=["a3-3c", "argus-tsi", "a3-3"]),
            v("vw-tsi15", "1.5 TFSI (35 TFSI)", "150 ch", E, 2017, 2020),
            v("vw-tsi10", "1.0 TFSI (30 TFSI)", "115 ch", E, 2016, 2020, dit="Suffisant au quotidien. À préférer en boîte manuelle."),
            v("vw-ea211", "1.2 et 1.4 TFSI", "105 à 125 ch", E, 2012, 2016),
            v("vw-20tsi", "1.8 et 2.0 TFSI", "180 ou 190 ch", E, 2012, 2020),
            v("vw-20tdi-150", "2.0 TDI (35 TDI)", "150 ch", D, 2012, 2020, top=True),
            v("vw-16tdi", "1.6 TDI (30 TDI)", "110 ou 116 ch", D, 2013, 2020, src=["a3-3c", "troca", "tdi16"]),
            v("vw-16tdi-105", "1.6 TDI", "105 ch", D, 2012, 2014, src=["a3-3c", "tdi16"]),
            v("vw-20tdi-184", "2.0 TDI", "184 ch", D, 2013, 2020),
            v("vw-phev", "A3 e-tron hybride rechargeable", "204 ch", H, 2014, 2020, src=["a3-3m"]),
            v("vw-gti", "S3 et RS3", "300 à 400 ch", E, 2013, 2020),
            v("dsg7", "Boîte S tronic 7 des petits moteurs", "", B, 2012, 2020),
            v("dsg6", "Boîte S tronic des 2.0 TDI et S3", "", B, 2012, 2020)]),
        g("A3 de 4e génération (8Y)", 2020, None, "a3-4", ["w-a3-4"], [
            v("vw-tsi15", "35 TFSI (1.5)", "150 ch", E, 2020, None, avis="moy", dit="Le même moteur est conseillé par L'argus ailleurs, mais des propriétaires d'A3 signalent des avaries après une surchauffe.", points=[("eau", "Le niveau ne doit pas baisser."), ("logiciel", "À-coups à froid à faire corriger.")], src=["a3-4", "troca"]),
            v("peu-recul", "30 TFSI", "110 ou 116 ch", E, 2020, None, src=["a3-4"]),
            v("peu-recul", "35 TDI (2.0)", "150 ch", D, 2020, None, src=["a3-4"]),
            v("vw-20tdi-recent", "30 TDI (2.0)", "116 ch", D, 2020, None, dit="Sobre, mais l'antipollution n'aime pas la ville."),
            v("vw-20tdi-184", "40 TDI (2.0)", "200 ch", D, 2020, 2024, dit="Puissant. Une consommation d'huile est signalée par des propriétaires.", points=[("huile", "Regardez la jauge.")], src=["a3-4"]),
            v("vw-phev", "40 TFSI e et 45 TFSI e, hybrides rechargeables", "204 à 272 ch", H, 2020, None, src=["a3-4"]),
            v("dsg7", "Boîte S tronic 7 des petits moteurs", "", B, 2020, None, src=["a3-4", "dq200"])]),
        g("A3 de 2e génération (8P)", 2003, 2012, "a3-2", ["w-a3-2"], [
            v("vw-20tdi-2008", "2.0 TDI à partir d'avril 2008", "140 ch", D, 2008, 2012, top=True),
            v("vw-20tdi-2008", "2.0 TDI", "170 ch", D, 2006, 2012, avis="moy", dit="Efficace sur autoroute, mais plus complexe que le 140 ch.", points=[("injecteurs", "La pompe peut produire de la limaille, qui abîme les injecteurs."), ("fap", "Se bouche en ville."), ("volant", "À écouter au ralenti.")], src=["tdi20", "a3-2m"]),
            v("vw-atmo", "1.6 et 2.0 sans turbo", "102 à 150 ch", E, 2003, 2010),
            v("vw-20-ancien", "2.0 TFSI", "200 ch", E, 2004, 2012),
            v("vw-19tdi", "1.9 TDI", "105 ch", D, 2003, 2009),
            v("vw-16tdi-105", "1.6 TDI", "90 ou 105 ch", D, 2009, 2012, src=["a3-2", "a3-2m"]),
            v("vw-chaine", "1.2 et 1.4 TFSI", "105 ou 125 ch", E, 2007, 2012),
            v("vw-18", "1.8 TFSI", "160 ch", E, 2007, 2012),
            v("vw-20tdi-ancien", "2.0 TDI avant avril 2008", "140 ch", D, 2003, 2008),
            v("dsg7", "Boîte S tronic 7 des petits moteurs", "", B, 2008, 2012, src=["argus-dsg", "a3-2"])])],
    "bmw-serie-1": [
        g("Série 1 (F20), propulsion", 2011, 2019, "serie1-2", ["w-f20"], [
            v("b47", "116d, 118d et 120d après restylage", "116 à 190 ch", D, 2015, 2019, top=True, dit="La 118d de 150 ch est le diesel conseillé par Caradisiac. Évitez les versions d'avant avril 2015."),
            v("b48", "120i et 125i", "184 ou 224 ch", E, 2016, 2019, top=True),
            v("b38", "116i et 118i après restylage", "109 ou 136 ch", E, 2015, 2019),
            v("n47", "114d à 125d avant restylage", "95 à 218 ch", D, 2011, 2015),
            v("n13", "114i, 116i, 118i d'avant 2015 et 120i de 177 ch", "102 à 177 ch", E, 2011, 2016),
            v("n20", "125i avant restylage", "218 ch", E, 2012, 2016),
            v("zf8", "Boîte automatique 8 rapports", "", B, 2011, 2019)]),
        g("Série 1 (F40), traction", 2019, 2024, "serie1-3", ["w-f40"], [
            v("f40-d", "118d et 120d", "150 ou 190 ch", D, 2019, 2024, top=True),
            v("b48-f40", "120i", "178 ch", E, 2020, 2024, top=True),
            v("f40-116d", "116d", "116 ch", D, 2019, 2024),
            v("f40-ess", "116i et 118i", "109 à 140 ch", E, 2019, 2024),
            v("dkg7", "Boîte automatique 7 rapports", "", B, 2019, 2024, dit="Jugée rapide et douce par Caradisiac. Des propriétaires signalent des à-coups.", src=["serie1nc", "serie1n"])])],
    "mercedes-classe-a": [
        g("Classe A 3 (W176)", 2012, 2018, "classea-3", ["classea3"], [
            v("mb-180", "A 180 et A 200 essence", "122 ou 156 ch", E, 2012, 2018, top=True),
            v("mb-180", "A 160 essence", "102 ch", E, 2015, 2018, dit="Même moteur, en moins puissant."),
            v("mb-om651", "A 200 CDI et A 220 CDI", "136 à 177 ch", D, 2012, 2018),
            v("mb-15d", "A 160 d et A 180 d (moteur 1.5)", "90 ou 109 ch", D, 2012, 2018),
            v("mb-250", "A 220 et A 250", "184 ou 211 ch", E, 2012, 2018),
            v("dct-mb", "Boîte automatique 7G-DCT", "", B, 2012, 2018)]),
        g("Classe A 4 (W177)", 2018, None, "classea-4", ["w-w177"], [
            v("mb-13", "A 160 et A 180", "109 ou 136 ch", E, 2018),
            v("mb-13-163", "A 200", "163 ch", E, 2018),
            v("mb-180d-4", "A 180 d", "116 ch", D, 2018, None, dit="Sobre. Moteur 1.5 d'origine Renault jusqu'en octobre 2020, puis 2.0 Mercedes."),
            v("mb-200d-4", "A 200 d", "150 ch", D, 2018),
            v("mb-phev", "A 250 e hybride rechargeable", "218 ch", H, 2019),
            v("mb-250-4", "A 220 et A 250", "190 ou 224 ch", E, 2018),
            v("dct-mb", "Boîte automatique à double embrayage", "", B, 2018, None, dit="Essayez-la longuement : patinage et à-coups signalés.", src=["classea4"])])],
    "renault-megane": [
        g("Mégane 4", 2016, 2024, "megane-4", ["w-megane4"], [
            v("tce13", "1.3 TCe", "115 à 160 ch", E, 2018, 2024, top=True, dit="L'essence conseillée par Caradisiac, en 140 ch."),
            v("bluedci17", "1.7 Blue dCi", "150 ch", D, 2019, 2020, top=True),
            v("dci15", "1.5 dCi", "90 ou 110 ch", D, 2016, 2018, dit="Sobre et connu de tous les garages. Préférez le 110 ch, le 90 est un peu juste.", src=["megane4c", "captur1", "dci15"]),
            v("bluedci-apres", "1.5 Blue dCi fabriqué après mars 2020", "115 ch", D, 2020, 2023),
            v("bluedci", "1.5 Blue dCi jusqu'en mars 2020", "95 ou 115 ch", D, 2018, 2020),
            v("dci16", "1.6 dCi", "130 ou 165 ch", D, 2016, 2018, dit="« Très bien » selon Caradisiac, mais son turbo peut lâcher tôt."),
            v("tce12-apres", "1.2 TCe fabriqué après juillet 2016", "100 ou 130 ch", E, 2016, 2018),
            v("tce12", "1.2 TCe fabriqué jusqu'en juillet 2016", "100 ou 130 ch", E, 2016, 2016),
            v("tce16", "1.6 TCe GT", "205 ch", E, 2016, 2018),
            v("rs", "Mégane R.S. (1.8)", "280 ou 300 ch", E, 2018, 2023),
            v("ren-phev", "E-Tech hybride rechargeable", "160 ch", H, 2020, 2023),
            v("edc", "Boîte automatique EDC", "", B, 2016, 2024, dit="Agréable. Les casses sont rares, mais très chères : Renault aide selon le kilométrage.", src=["megane4c", "edc"])])],
    "ford-fiesta": [
        g("Fiesta 7", 2017, 2023, "fiesta-7", ["w-fiesta7"], [
            v("ecoboost-h", "1.0 EcoBoost Hybrid (mHEV)", "125 ou 155 ch", E, 2020, 2023, top=True),
            v("ford-11", "1.1", "70 à 85 ch", E, 2017, 2023),
            v("ecoboost", "1.0 EcoBoost sans hybridation", "85 à 140 ch", E, 2017, 2023,
              dit="Courroie dans l'huile sur les premières, chaîne sur les dernières. Les sources situent le changement entre 2018 et 2020 : seul le numéro de série tranche.",
              preuve="La confirmation par Ford que le moteur a une chaîne. Sinon, la facture de la courroie et toutes les vidanges."),
            v("ford-tdci", "1.5 TDCi", "85 ou 120 ch", D, 2017, 2020),
            v("ford-st", "Fiesta ST (1.5)", "200 ch", E, 2018, 2023)]),
        g("Fiesta 6", 2008, 2017, "fiesta-6", ["w-fiesta6"], [
            v("ford-125", "1.25", "60 ou 82 ch", E, 2008, 2017, top=True),
            v("ford-14", "1.4", "96 ch", E, 2008, 2012),
            v("ford-tdci", "1.4, 1.5 et 1.6 TDCi", "70 à 95 ch", D, 2008, 2017),
            v("ford-st", "Fiesta ST (1.6)", "182 ou 200 ch", E, 2012, 2017, dit="Sportive : surveillez la surchauffe et vérifiez qu'elle est d'origine."),
            v("ecoboost", "1.0, dont EcoBoost", "65 à 140 ch", E, 2012, 2017),
            v("powershift", "Boîte automatique Powershift", "", B, 2012, 2017)])],
    "opel-corsa": [
        g("Corsa F (moteurs Peugeot)", 2019, None, "corsa-6", ["w-corsa6"], [
            v("psa-elec", "Corsa électrique, fabriquée après novembre 2022", "136 ou 156 ch", L, 2022, None, src=["argus-chargeur", "argus-bms", "corsa6"]),
            v("psa-elec-av", "Corsa-e, fabriquée avant novembre 2022", "136 ch", L, 2020, 2022, points=[("batterie", "Chargeur de bord défaillant sur des voitures fabriquées avant novembre 2022 : testez une recharge."), ("moteur", "Moteur électrique à remplacer sur des voitures fabriquées jusqu'en janvier 2021.")], src=["argus-corsae", "argus-chargeur", "corsa6"]),
            v("puretech-chaine", "1.2 hybride à chaîne", "100 à 145 ch", H, 2024, None, src=["corsa6", "stellantis-rappels"]),
            v("puretech", "1.2 essence à courroie", "75 à 130 ch", E, 2019, 2024),
            v("bluehdi15", "1.5 Diesel", "100 ch", D, 2019, 2023, src=["bluehdi-stellantis", "corsa6", "adblue"]),
            v("edcs6", "Boîte automatique des hybrides", "", B, 2024, None, src=["208iia", "corsa6"])]),
        g("Corsa E (moteurs Opel)", 2014, 2019, "corsa-5", ["w-corsa5"], [
            v("opel-10t", "1.0 Turbo", "90 ou 115 ch", E, 2014, 2018, top=True),
            v("opel-14", "1.4", "75 ou 90 ch", E, 2014, 2019, top=True),
            v("opel-14t", "1.4 Turbo", "100 ou 150 ch", E, 2014, 2019),
            v("opel-12", "1.2", "70 ch", E, 2014, 2019),
            v("opel-13d", "1.3 CDTI", "75 ou 95 ch", D, 2014, 2018),
            v("easyr", "Boîte pilotée Easytronic", "", B, 2014, 2019, dit="Boîte pilotée à un seul embrayage : lente, avec des à-coups et des refus de rapport signalés.", points=[("boite", "Essayez-la longuement, en côte et en marche arrière.")], src=["corsa5"])])],
    "volkswagen-tiguan": [
        g("Tiguan 2", 2016, 2024, "tiguan-2", ["w-tiguan2"], [
            v("vw-20tdi-150", "2.0 TDI", "150 ch", D, 2016, 2024, top=True, dit="Le diesel conseillé par Caradisiac, en boîte manuelle. Surveillez l'huile et l'eau.", src=["tiguan2c", "troca", "tiguan2"]),
            v("vw-tsi15", "1.5 TSI", "130 ou 150 ch", E, 2018, 2024, top=True, dit="L'essence conseillée par Caradisiac. À-coups à froid sur les premiers, corrigés par mise à jour.", src=["tiguan2c", "troca", "tiguan2"]),
            v("vw-20tdi-190", "2.0 TDI", "190 ch", D, 2016, 2020),
            v("vw-ea211", "1.4 TSI", "125 ou 150 ch", E, 2016, 2018, dit="Moteur sain. Un bruit au démarrage peut venir de la pompe à huile sur le 150 ch.", src=["tiguan2c", "golf7"]),
            v("vw-20tsi", "2.0 TSI", "180 à 245 ch", E, 2016, 2024, src=["troca", "tiguan2"]),
            v("peu-recul", "2.0 TDI à double injection d'AdBlue", "122 ou 200 ch", D, 2020, 2024, src=["tiguan2"]),
            v("vw-20tdi-184", "2.0 TDI biturbo", "240 ch", D, 2016, 2020, dit="Très puissant, donc exigeant pour la boîte et la transmission.", points=[("boite", "Vibrations ou à-coups : boîte ou volant moteur."), ("volant", "À écouter au ralenti.")], src=["tiguan2"]),
            v("vw-phev", "eHybrid rechargeable", "245 ch", H, 2020, 2022, src=["golf8f"]),
            v("dsg7", "Boîte automatique DSG", "", B, 2016, 2024, dit="Parfois en mode secours vers 60 000 km. Essai long indispensable.", points=[("boite", "Bloc de commande à remplacer, bruits de frottement.")], src=["tiguan2c", "tiguan2"])])],
    "peugeot-208": [
        g("208 II", 2019, None, "208-2", ["208iia"], [
            v("psa-elec", "e-208 fabriquée après novembre 2022", "136 ou 156 ch", L, 2022),
            v("psa-elec-av", "e-208 fabriquée avant novembre 2022", "136 ch", L, 2019, 2022),
            v("puretech-chaine", "1.2 à chaîne, dont hybrides", "100 à 145 ch", H, 2023, None, src=["208iia", "puretech-gen3", "stellantis-rappels"]),
            v("puretech", "1.2 PureTech à courroie", "75, 100 ou 130 ch", E, 2019, 2025, dit="Des versions à courroie ont encore été vendues jusqu'en 2025. Faites confirmer le type avec le numéro de série.", src=["208iia", "puretech-ufc", "puretech-stellantis", "puretech-caradisiac"]),
            v("bluehdi15", "1.5 BlueHDi", "100 ch", D, 2019, 2023, src=["208iia", "bluehdi-ufc", "bluehdi-stellantis", "adblue"]),
            v("eat", "Boîte automatique EAT8", "", B, 2019, None, src=["208-2f"]),
            v("edcs6", "Boîte automatique e-DCS6 des hybrides", "", B, 2023, None, src=["208iia", "208-2f"])]),
        g("208 I", 2012, 2019, "208-1", ["w-208i"], [
            v("hdi16", "1.6 e-HDi", "92 ch", D, 2012, 2015, top=True, dit="Le diesel conseillé par L'argus et par Caradisiac sur cette 208, sans AdBlue.", src=["argus-208", "208c", "argus-psa"]),
            v("bluehdi16", "1.6 BlueHDi", "75, 100 ou 120 ch", D, 2015, 2018),
            v("hdi16-112", "1.6 e-HDi", "115 ch", D, 2012, 2015, src=["argus-psa", "208-1m"]),
            v("hdi14", "1.4 HDi", "68 ch", D, 2012, 2015),
            v("thp", "1.6 THP et GTi", "155 à 208 ch", E, 2012, 2018, src=["208c", "208-1m"]),
            v("vti", "1.4 VTi et 1.6 VTi", "95 ou 120 ch", E, 2012, 2015),
            v("puretech", "1.0 VTi, 1.2 VTi et 1.2 PureTech", "68 à 110 ch", E, 2012, 2019),
            v("bluehdi15", "1.5 BlueHDi", "100 ch", D, 2018, 2019),
            v("eat", "Boîte automatique EAT6", "", B, 2015, 2019, src=["308c", "208-1e"]),
            v("etg", "Boîte pilotée ETG", "", B, 2012, 2017)])],
    "renault-clio": [
        g("Clio 5", 2019, None, "clio-5", ["clio5"], [
            v("tce13", "1.3 TCe", "130 ou 140 ch", E, 2019, 2023, top=True, dit="Le choix essence de L'argus sur cette Clio.", src=["clio5", "clio5f"]),
            v("bluedci-apres", "1.5 Blue dCi fabriqué après mars 2020", "85 ou 100 ch", D, 2020, None, src=["clio5", "duster2"]),
            v("sce10", "1.0 SCe", "65 ou 75 ch", E, 2019, 2023, src=["clio5"], dit="Sans turbo, pour la ville. L'argus ne cite qu'un souci de capteurs antipollution.", points=[("logiciel", "Voyant antipollution : mise à jour ou capteur.")]),
            v("tce10", "1.0 TCe, dont GPL", "90 ou 100 ch", E, 2019),
            v("bluedci", "1.5 Blue dCi jusqu'en mars 2020", "85 ou 115 ch", D, 2019, 2020, src=["clio5", "duster2"]),
            v("etech", "E-Tech hybride", "140 ou 145 ch", H, 2020),
            v("edc", "Boîte automatique EDC", "", B, 2019, 2023, src=["clio5f"])]),
        g("Clio 4", 2012, 2020, "clio-4", ["w-clio4"], [
            v("dci15", "1.5 dCi à partir de 2015", "75, 90 ou 110 ch", D, 2015, 2019, top=True, dit="Le 90 ch est le diesel conseillé par Caradisiac. L'argus situe les faiblesses de ce moteur avant 2015.", src=["clio4c", "captur1", "dci15"]),
            v("tce09", "0.9 TCe", "75 ou 90 ch", E, 2012, 2020),
            v("ren-12-16v", "1.2 16v", "65 ou 75 ch", E, 2012, 2018, src=["clio4c", "clio4"], dit="Vieux moteur simple, sans turbo. Caradisiac le juge trop poussif."),
            v("dci15-ancien", "1.5 dCi avant 2015", "75 ou 90 ch", D, 2012, 2015),
            v("tce12-apres", "1.2 TCe fabriqué après juillet 2016", "120 ch", E, 2016, 2018),
            v("tce12", "1.2 TCe fabriqué jusqu'en juillet 2016", "120 ch", E, 2013, 2016, src=["tce12", "clio4c", "tce12-c"]),
            v("rs", "Clio R.S. (1.6)", "200 ou 220 ch", E, 2013, 2018, points=[("modif", "Vérifiez qu'elle est d'origine."), ("boite", "Boîte EDC à essayer longuement."), ("turbo", "Coupures à l'accélération signalées.")], src=["clio4"]),
            v("edc", "Boîte automatique EDC", "", B, 2013, 2019)])],
    "volkswagen-polo": [
        g("Polo 6", 2017, None, "polo-6", ["w-polo6"], [
            v("vw-tsi10", "1.0 TSI", "95 à 116 ch", E, 2017, None, top=True, dit="L'essence conseillée par Caradisiac, en 95 ch. Quelques injecteurs remplacés, rien de grave et répandu."),
            v("vw-mpi", "1.0 MPI", "65 à 80 ch", E, 2017, None, src=["polo6c", "polo6"]),
            v("vw-tsi15", "1.5 TSI", "150 ch", E, 2018, 2021, src=["troca", "polo6", "tsi15"]),
            v("vw-16tdi-105", "1.6 TDI", "80 ou 95 ch", D, 2017, 2020, dit="Sobre et conseillé par Caradisiac pour la route. Des propriétaires signalent huile et eau qui baissent.", points=[("huile", "Consommation signalée."), ("eau", "Pompe à eau en cause sur ce moteur jusqu'en décembre 2019."), ("fap", "Se bouche en ville.")], src=["polo6c", "troca", "polo6"]),
            v("vw-gti", "GTI (2.0 TSI)", "200 ou 207 ch", E, 2017, 2025, src=["troca", "a3-3"]),
            v("dsg7", "Boîte automatique DSG7", "", B, 2017, None, dit="Plus fiable qu'avant selon Caradisiac, à condition d'un entretien rigoureux.", src=["polo6c", "dq200"])]),
        g("Polo 5", 2009, 2017, "polo-5", ["w-polo5"], [
            v("vw-ea211", "1.2 TSI après restylage", "90 ou 110 ch", E, 2014, 2017, top=True, dit="Passé de la chaîne à la courroie en avril 2014 : c'est la date à retenir.", src=["argus-tsi", "golf7c", "distribution"]),
            v("vw-mpi", "1.0 MPI", "60 ou 75 ch", E, 2014, 2017),
            v("vw-tsi10", "1.0 TSI", "95 ou 110 ch", E, 2014, 2017, src=["troca", "tsi10"]),
            v("vw-mpi", "1.4", "85 ch", E, 2009, 2014, dit="Essence sans turbo, sans défaut grave et répandu trouvé. Quelques boîtes manuelles cassées.", points=[("eau", "Pompe à eau à surveiller."), ("volant", "Passez toutes les vitesses, sans craquement.")], src=["polo5c", "polo5"]),
            v("vw-12tdi", "1.2 TDI", "75 ch", D, 2010, 2014),
            v("vw-16tdi-105", "1.6 TDI", "75 à 105 ch", D, 2009, 2014, dit="Prenez le 105 ch, conseillé par Caradisiac. Sur les 75 et 90 ch, les injecteurs cassent souvent.", points=[("injecteurs", "Claquements ou casse, parfois avant 20 000 km sur les 75 et 90 ch."), ("egr", "Radiateur de vanne EGR en cause."), ("fap", "Se bouche en ville.")], src=["polo5c", "polo5"]),
            v("vw-14tdi", "1.4 TDI", "75 à 105 ch", D, 2014, 2017),
            v("vw-chaine", "1.2", "60 ou 70 ch", E, 2009, 2014, avis="moy", dit="Petit moteur simple, mais des chaînes détendues sont signalées par des propriétaires.", points=[("chaine", "Le tendeur laisse la chaîne se détendre.")], src=["distribution", "polo5"]),
            v("vw-chaine", "1.2 TSI avant restylage", "90 ou 105 ch", E, 2010, 2014, src=["argus-tsi", "distribution", "polo5"]),
            v("vw-gti14", "GTI (1.4 TSI)", "180 ch", E, 2010, 2014),
            v("dsg7", "Boîte automatique DSG7", "", B, 2009, 2017)])],
    "toyota-yaris": [
        g("Yaris 4", 2020, None, "yaris-4", ["yaris4a"], [
            v("toy-hyb", "1.5 hybride", "116 ou 130 ch", H, 2020, None, top=True, dit="Notée 4,5 sur 5 par L'argus. Seul vrai défaut : une petite batterie 12 V trop faible, jusqu'en janvier 2024.", src=["yaris4a", "yaris4c", "adac26"]),
            v("toy-na", "1.0 et 1.5 essence", "70 ou 120 ch", E, 2020)]),
        g("Yaris 3", 2011, 2020, "yaris-3", ["yaris3a"], [
            v("toy-hyb", "1.5 hybride", "100 ch", H, 2012, 2020, top=True, dit="« Idéal en ville, frugal et fiable » : le choix de L'argus."),
            v("toy-10", "1.0 VVT-i", "69 ch", E, 2011, 2020),
            v("toy-15", "1.5 VVT-i", "111 ch", E, 2017, 2020),
            v("toy-133", "1.33 VVT-i", "99 ch", E, 2011, 2017),
            v("toy-14d", "1.4 D-4D", "90 ch", D, 2011, 2020)])],
    "dacia-sandero": [
        g("Sandero 3", 2020, None, "sandero-3", ["sandero3"], [
            v("tce10-apres", "1.0 TCe et ECO-G fabriqués depuis octobre 2024", "90 à 110 ch", E, 2024, None),
            v("sce10", "1.0 SCe", "65 ch", E, 2020, None, dit="Sans turbo, à réserver à la ville. Faites vérifier le rappel d'octobre 2021.", points=[("rappel", "Fuite de carburant possible : voitures de février 2020 à septembre 2021.")], src=["sandero3", "sandero3c"]),
            v("tce10-dacia", "1.0 TCe et ECO-G jusqu'à l'été 2024", "90 à 110 ch", E, 2020, 2024)]),
        g("Sandero 2", 2012, 2020, "sandero-2", ["sandero2a"], [
            v("sce10", "1.0 SCe", "75 ch", E, 2017, 2020, top=True, src=["sandero2a", "sandero2"], dit="Sans turbo, simple et pas cher. L'argus ne lui reproche aucune panne. Suffisant en ville."),
            v("dci15", "1.5 dCi à partir de 2015", "75 ou 90 ch", D, 2015, 2018, src=["sandero2a", "captur1", "sandero2"], dit="Le diesel à préférer selon L'argus. Vérifiez la pression d'huile : aucun voyant ne doit s'allumer."),
            v("ren-12-16v", "1.2 16v", "75 ch", E, 2012, 2016, src=["sandero2a", "sandero2"]),
            v("tce09", "0.9 TCe", "90 ch", E, 2012, 2020, dit="Le choix de L'argus, à partir de 2016. Écoutez sa chaîne à froid."),
            v("dci15-ancien", "1.5 dCi avant 2015", "75 ou 90 ch", D, 2012, 2015),
            v("bluedci", "1.5 Blue dCi", "75 ou 95 ch", D, 2019, 2020, src=["bluedci-a", "sandero2a", "sandero2m"], dit="À vérifier de près : L'argus cite une consommation d'huile jusqu'en avril 2020 et une pompe AdBlue fragile.", points=[("huile", "Regardez la jauge : reprogrammation, voire moteur à remplacer."), ("adblue", "Pompe en cause jusqu'à la fin de la production.")]),
            v("tce10", "1.0 TCe et ECO-G", "100 ch", E, 2020, 2020, src=["duster2", "clio5"]),
            v("easyr", "Boîte pilotée Easy-R", "", B, 2016, 2020)])],
    "citroen-c3": [
        g("C3 III", 2016, 2024, "c3-3", ["w-c3"], [
            v("bluehdi16", "1.6 BlueHDi", "75 ou 100 ch", D, 2016, 2018),
            v("puretech", "1.2 PureTech", "68 à 110 ch", E, 2016, 2024),
            v("bluehdi15", "1.5 BlueHDi", "100 ch", D, 2018, 2024),
            v("eat", "Boîte automatique EAT6", "", B, 2016, 2024, src=["308c", "308-2f"])]),
        g("C3 II", 2009, 2017, None, ["w-c3", "c3iia"], [
            v("hdi16", "1.6 HDi", "90 ou 92 ch", D, 2009, 2014, top=True, dit="Le choix de L'argus : souple, sobre et polyvalent.", src=["c3iia", "argus-psa", "c3-2f"]),
            v("bluehdi16", "1.6 BlueHDi", "75 ou 100 ch", D, 2014, 2017),
            v("tu", "1.1 et 1.4", "60 ou 73 ch", E, 2009, 2012),
            v("vti", "1.4 VTi et 1.6 VTi", "95 ou 120 ch", E, 2009, 2014),
            v("hdi14", "1.4 HDi", "68 ch", D, 2009, 2015, src=["argus-psa", "c3-2f"]),
            v("hdi16-112", "1.6 HDi", "112 ou 115 ch", D, 2009, 2014),
            v("puretech", "1.0 VTi, 1.2 VTi et 1.2 PureTech", "68 à 110 ch", E, 2012, 2017),
            v("etg", "Boîte pilotée BMP ou ETG", "", B, 2009, 2017)])],
    "volkswagen-golf": [
        g("Golf 8", 2020, None, "golf-8", ["w-golf8"], [
            v("vw-tsi15", "1.5 TSI et 1.5 eTSI", "116 à 150 ch", E, 2020, None, top=True, dit="Le même moteur est conseillé par L'argus sur le T-Roc. Les défauts de la Golf 8 viennent surtout de l'électronique.", src=["troca", "golf8f", "tsi15"]),
            v("vw-tsi10", "1.0 TSI et 1.0 eTSI", "90 ou 110 ch", E, 2020, 2024, avis="moy", dit="Suffisant au quotidien. Surveillez le niveau d'eau : des baisses sont signalées.", points=[("eau", "Joint de pompe à eau, durite ou vase d'expansion.")], src=["troca", "golf8f"]),
            v("vw-20tdi-recent", "2.0 TDI", "115 à 200 ch", D, 2020),
            v("vw-phev", "eHybrid et GTE", "204 à 272 ch", H, 2020, None, src=["golf8f", "a3-4"]),
            v("vw-gti", "GTI et R", "245 à 333 ch", E, 2020, None, avis="na", dit="Trop peu d'avis publiés pour trancher.", src=["golf8f"]),
            v("dsg7", "Boîte automatique DSG7", "", B, 2020, None, src=["troca", "golf8f", "dq200"])]),
        g("Golf 7", 2012, 2020, "golf-7", ["w-golf7"], [
            v("vw-20tdi-150", "2.0 TDI", "150 ch", D, 2012, 2020, top=True, dit="Le diesel conseillé par Caradisiac : il évite les soucis de turbo du 1.6 TDI.", src=["golf7c", "troca", "tdi20"]),
            v("vw-tsi15", "1.5 TSI", "130 ou 150 ch", E, 2017, 2020, top=True),
            v("vw-tsi10", "1.0 TSI", "85 à 115 ch", E, 2015, 2020),
            v("vw-ea211", "1.2 et 1.4 TSI", "85 à 150 ch", E, 2012, 2018, dit="Moteurs à courroie. Le 1.4 de 140 ch est l'essence conseillée par Caradisiac."),
            v("vw-16tdi", "1.6 TDI", "90, 110 ou 115 ch", D, 2013, 2020),
            v("vw-16tdi-105", "1.6 TDI", "105 ch", D, 2012, 2014),
            v("vw-20tdi-184", "2.0 TDI GTD", "184 ch", D, 2013, 2020, src=["tdi20"]),
            v("vw-gti", "GTI et R", "220 à 310 ch", E, 2013, 2020, src=["tuv-golf", "a3-3"]),
            v("vw-phev", "GTE hybride rechargeable", "204 ch", H, 2014, 2020, src=["a3-3m"]),
            v("vw-tgi-elec", "e-Golf électrique", "115 ou 136 ch", L, 2014, 2020),
            v("dsg7", "Boîte automatique DSG7 des petits moteurs", "", B, 2012, 2020)])],
    "peugeot-308": [
        g("308 III", 2021, None, "308-3", ["308iiia"], [
            v("puretech-chaine", "1.2 hybride à chaîne", "136 ou 145 ch", H, 2024, None, dit="Le choix de L'argus, mais encore sous surveillance à cause de sa boîte.", src=["308iiia", "puretech-gen3", "stellantis-rappels"]),
            v("bluehdi15-apres", "1.5 BlueHDi après janvier 2023", "130 ch", D, 2023, None, src=["308iiia", "bluehdi-stellantis"]),
            v("psa-phev", "Hybrides rechargeables", "180 ou 225 ch", H, 2021, None, src=["308iiia", "3008-2f"]),
            v("psa-elec-av", "e-308 électrique", "156 ch", L, 2023, None, dit="Récente. L'argus cite des refus de démarrer, corrigés à l'automne 2024.", points=[("logiciel", "Calculateur à mettre à jour sur les voitures d'avant octobre 2024."), ("batterie", "Testez une recharge complète.")], src=["308iiia"]),
            v("puretech", "1.2 PureTech à courroie", "110 ou 130 ch", E, 2021, 2024, src=["308iiia", "puretech-ufc", "puretech-stellantis", "puretech-caradisiac"]),
            v("bluehdi15", "1.5 BlueHDi jusqu'en janvier 2023", "130 ch", D, 2021, 2023, src=["308iiia", "bluehdi-ufc", "bluehdi-stellantis", "adblue"])]),
        g("308 II", 2013, 2021, "308-2", ["w-308ii"], [
            v("bluehdi20", "2.0 BlueHDi", "150 ou 180 ch", D, 2014, 2020),
            v("hdi16", "1.6 HDi", "92 ch", D, 2013, 2015, src=["argus-psa", "308-2f"]),
            v("puretech16", "1.6 PureTech GT", "225 ch", E, 2017, 2019),
            v("bluehdi16", "1.6 BlueHDi", "100 ou 120 ch", D, 2014, 2018, dit="Conseillé par Caradisiac en 120 ch. Deux pièces à surveiller : le réservoir d'AdBlue et une poulie de distribution.", src=["308c", "argus-psa", "bluehdi16", "adblue"]),
            v("hdi16-112", "1.6 e-HDi", "115 ch", D, 2013, 2015, src=["argus-psa", "308-2f"]),
            v("thp", "1.6 THP", "125 à 270 ch", E, 2013, 2018, src=["308-2f", "distribution"]),
            v("puretech", "1.2 PureTech", "82 à 130 ch", E, 2013, 2021),
            v("bluehdi15", "1.5 BlueHDi", "100 ou 130 ch", D, 2017, 2021),
            v("eat", "Boîte automatique EAT6 ou EAT8", "", B, 2014, 2021, src=["308c", "308-2f"])])],
    "renault-captur": [
        g("Captur II", 2020, None, "captur-2", ["w-captur2"], [
            v("tce13", "1.3 TCe", "130 à 160 ch", E, 2020, None, top=True, src=["clio5", "captur2f", "tce13"]),
            v("bluedci", "1.5 Blue dCi", "95 ou 115 ch", D, 2020, 2020, dit="Peu vendu et vite arrêté. Les premiers tombent dans la période du défaut d'huile (jusqu'en mars 2020).", src=["bluedci-a", "captur2f"]),
            v("tce10", "1.0 TCe, dont GPL", "90 ou 100 ch", E, 2020, None, dit="Un peu juste pour le poids de la voiture, avec plusieurs défauts corrigés en cours de route.", src=["clio5", "captur2f"]),
            v("etech", "E-Tech hybride ou rechargeable", "145 ou 160 ch", H, 2020),
            v("edc", "Boîte automatique EDC", "", B, 2020, None, src=["captur2f"])]),
        g("Captur I", 2013, 2019, "captur-1", ["captur1"], [
            v("tce13", "1.3 TCe", "130 ou 150 ch", E, 2018, 2019, top=True, dit="Le choix essence de L'argus, en manuelle comme en automatique.", src=["captur1", "tce13"]),
            v("dci15", "1.5 dCi à partir de 2015", "90 ou 110 ch", D, 2015, 2019, top=True, dit="Le diesel choisi par L'argus, en 110 ch.", src=["captur1", "dci15"]),
            v("tce09", "0.9 TCe", "90 ch", E, 2013, 2019, dit="Suffisant en ville. Écoutez sa chaîne à froid.", src=["captur1", "tce09"]),
            v("dci15-ancien", "1.5 dCi avant 2015", "90 ch", D, 2013, 2015),
            v("tce12", "1.2 TCe", "120 ch", E, 2013, 2018, dit="L'argus le déconseille vivement : il brûle son huile et ses soupapes peuvent fondre.", src=["captur1", "captur1c", "tce12"]),
            v("edc", "Boîte automatique EDC", "", B, 2013, 2019)])],
    "peugeot-2008": [
        g("2008 II", 2020, None, "2008-2", ["2008iia"], [
            v("psa-elec", "e-2008 fabriqué après novembre 2022", "136 ou 156 ch", L, 2022, None, src=["argus-chargeur", "argus-bms", "tuv27-listes"]),
            v("psa-elec-av", "e-2008 fabriqué avant novembre 2022", "136 ch", L, 2020, 2022, src=["argus-chargeur", "argus-corsae"]),
            v("bluehdi15-apres", "1.5 BlueHDi après janvier 2023", "130 ch", D, 2023, 2024, src=["2008iia", "bluehdi-stellantis"]),
            v("puretech-chaine", "1.2 hybride à chaîne", "136 ou 145 ch", H, 2024, None, src=["2008iia", "puretech-gen3", "stellantis-rappels"]),
            v("puretech", "1.2 PureTech à courroie", "100 à 155 ch", E, 2020, 2025, src=["2008iia", "puretech-ufc", "puretech-stellantis", "puretech-caradisiac"]),
            v("bluehdi15", "1.5 BlueHDi jusqu'en janvier 2023", "100 à 130 ch", D, 2020, 2023, src=["2008iia", "bluehdi-ufc", "bluehdi-stellantis", "adblue"]),
            v("eat", "Boîte automatique EAT8", "", B, 2020, None, src=["208-2f"])]),
        g("2008 I", 2013, 2019, "2008-1", ["2008ia"], [
            v("hdi16", "1.6 e-HDi", "92 ch", D, 2013, 2015, top=True, dit="Frugal, bon compromis selon L'argus, et sans AdBlue.", src=["2008ia", "argus-psa", "208c"]),
            v("bluehdi16", "1.6 BlueHDi", "75 à 120 ch", D, 2015, 2018),
            v("hdi14", "1.4 HDi", "68 ch", D, 2013, 2015, dit="Le choix de L'argus pour un usage quotidien, car il n'a pas d'AdBlue. Bruyant et peu puissant.", src=["2008ia", "argus-psa", "208c"]),
            v("hdi16-112", "1.6 e-HDi", "115 ch", D, 2013, 2015, src=["2008ia", "argus-psa"]),
            v("vti", "1.6 VTi", "120 ch", E, 2013, 2015),
            v("puretech", "1.2 VTi et 1.2 PureTech", "82 à 130 ch", E, 2013, 2019, src=["2008ia", "puretech-ufc", "puretech-stellantis", "puretech-courroie"]),
            v("bluehdi15", "1.5 BlueHDi", "100 ou 120 ch", D, 2018, 2019, src=["2008ia", "bluehdi-ufc", "bluehdi-stellantis", "adblue"]),
            v("etg", "Boîte pilotée ETG", "", B, 2013, 2017)])],
    "peugeot-3008": [
        g("3008 III", 2024, None, "3008-3", ["stellantis-rappels"], [
            v("puretech-chaine", "1.2 hybride à chaîne", "136 ou 145 ch", H, 2024),
            v("recent-hyb", "Hybride rechargeable et e-3008", "195 à 325 ch", H, 2024)]),
        g("3008 II", 2016, 2024, "3008-2", ["3008ii"], [
            v("puretech16", "1.6 PureTech, boîte EAT8", "180 ch", E, 2018, 2021, top=True, dit="Il « sort du lot » selon L'argus. Ce moteur n'est pas le 1.2 à courroie.", src=["3008ii", "3008-2f"]),
            v("bluehdi20", "2.0 BlueHDi", "150 ou 180 ch", D, 2016, 2020, dit="Le diesel à préférer pour la route. Avant mars 2020, contrôlez la pompe haute pression."),
            v("bluehdi16", "1.6 BlueHDi", "100 ou 120 ch", D, 2016, 2018, src=["3008ii", "argus-psa", "bluehdi16", "adblue"]),
            v("thp", "1.6 THP", "165 ch", E, 2016, 2018, src=["3008-2f"]),
            v("puretech-chaine", "1.2 hybride à chaîne", "136 ch", H, 2023, 2024, src=["3008ii", "3008-2f", "puretech-gen3"]),
            v("psa-phev", "Hybrides rechargeables", "180 à 300 ch", H, 2019, 2024, src=["3008ii", "3008-2f"]),
            v("puretech", "1.2 PureTech", "130 ch", E, 2016, 2024, src=["3008ii", "puretech-ufc", "puretech-stellantis", "puretech-courroie"]),
            v("bluehdi15", "1.5 BlueHDi", "130 ch", D, 2018, 2024, src=["3008ii", "bluehdi-ufc", "bluehdi-stellantis", "adblue"]),
            v("eat", "Boîte automatique EAT6 ou EAT8", "", B, 2016, 2024, src=["308c", "3008-2f"])])],
    "dacia-duster": [
        g("Duster II", 2018, 2024, "duster-2", ["duster2"], [
            v("tce13", "1.3 TCe", "130 ou 150 ch", E, 2018, 2024, top=True, dit="Le choix de L'argus et de Caradisiac, en 130 ch plutôt qu'en 150.", src=["duster2", "duster2c", "tce13"]),
            v("bluedci-apres", "1.5 Blue dCi fabriqué après mars 2020", "115 ch", D, 2020, 2024, src=["duster2", "duster2c"]),
            v("dci15", "1.5 dCi", "90 ou 110 ch", D, 2018, 2018, dit="Le diesel conseillé par Caradisiac, sans la pompe AdBlue de son successeur.", src=["duster2", "duster2c", "dci15"]),
            v("sce16", "1.6 SCe", "115 ch", E, 2018, 2019),
            v("tce12-apres", "1.2 TCe", "125 ch", E, 2018, 2018, dit="Vendu un an seulement. Consommation d'huile « assez rare » à cette date, et bruits de chaîne jusqu'en avril 2018.", points=[("huile", "Demandez une mesure de consommation d'huile."), ("chaine", "Écoutez à froid.")], src=["duster2", "duster2c"]),
            v("tce10-duster", "1.0 TCe et ECO-G", "90 ou 100 ch", E, 2019, 2024),
            v("bluedci", "1.5 Blue dCi jusqu'en mars 2020", "95 ou 115 ch", D, 2018, 2020, src=["duster2", "clio5"])]),
        g("Duster I", 2010, 2018, None, ["w-duster"], [
            v("dci15", "1.5 dCi à partir de 2013", "90 ou 110 ch", D, 2013, 2018, top=True, dit="Les pannes d'injecteurs et de distribution touchaient surtout 2010 et 2011. Aucun voyant d'huile ne doit s'allumer.", src=["duster1a", "duster1c", "dci15"]),
            v("ren-16-16v", "1.6 16v", "105 ch", E, 2010, 2015),
            v("sce16", "1.6 SCe", "115 ch", E, 2015, 2018),
            v("dci15-ancien", "1.5 dCi avant 2013", "85 à 110 ch", D, 2010, 2013, dit="Premières années plus fragiles : injecteurs et distribution.", points=[("injecteurs", "En cause jusqu'en juin 2011."), ("courroie", "Distribution usée trop tôt jusqu'en février 2011."), ("turbo", "À écouter à l'accélération.")], src=["duster1a", "duster1"]),
            v("tce12", "1.2 TCe", "125 ch", E, 2013, 2018, src=["duster1a", "tce12"])])],
    "toyota-c-hr": [
        g("C-HR II", 2024, None, "chr-2", ["w-chr"], [
            v("toy-recent", "1.8 et 2.0 hybrides", "140 à 223 ch", H, 2024)]),
        g("C-HR I", 2016, 2023, "chr-1", ["chra"], [
            v("toy-hyb", "2.0 hybride", "184 ch", H, 2019, 2023, top=True, dit="Le choix de L'argus : plus à l'aise sur route, avec la même mécanique simple.", src=["chra", "adac26", "chr"]),
            v("toy-hyb", "1.8 hybride", "122 ch", H, 2016, 2023, top=True, dit="Le C-HR I est noté 4,5 sur 5 par L'argus. Vérifiez la climatisation et le niveau d'eau.", src=["chra", "adac26", "chr"]),
            v("toy-12t", "1.2 Turbo", "116 ch", E, 2016, 2018)])],
    "toyota-corolla": [
        g("Corolla 12", 2019, None, "corolla-12", ["corollac", "w-corolla"], [
            v("toy-hyb", "1.8 hybride", "122 ou 140 ch", H, 2019, None, top=True, dit="« Une des autos les plus fiables du marché » selon Caradisiac. Le 140 ch arrive avec le restylage.", src=["corollac", "adac26", "corolla"]),
            v("toy-hyb", "2.0 hybride", "178 à 196 ch", H, 2019, None, dit="Pour ceux qui font beaucoup de route, avec la même mécanique simple.", src=["corollac", "adac26", "corolla"])])],
    "skoda-octavia": [
        g("Octavia IV", 2020, None, "octavia-4", ["w-octavia4"], [
            v("vw-tsi15", "1.5 TSI et eTSI", "115 ou 150 ch", E, 2020, None, top=True),
            v("vw-tsi10", "1.0 TSI", "110 ch", E, 2020, 2023),
            v("vw-20tdi-recent", "2.0 TDI", "115 à 200 ch", D, 2020),
            v("vw-phev", "iV hybride rechargeable", "204 ou 245 ch", H, 2020, 2023, src=["golf8f", "a3-4"]),
            v("dsg7", "Boîte automatique DSG7 des petits moteurs", "", B, 2020, None, src=["octavia4", "dq200"])]),
        g("Octavia III", 2013, 2020, "octavia-3", ["w-octavia3"], [
            v("vw-20tdi-150", "2.0 TDI", "150 ch", D, 2013, 2020, top=True, dit=OCTAVIA_150, src=["octaviac", "troca", "octavia3"]),
            v("vw-tsi15", "1.5 TSI", "150 ch", E, 2017, 2020, top=True),
            v("vw-tsi10", "1.0 TSI", "115 ch", E, 2016, 2020),
            v("vw-ea211", "1.2 et 1.4 TSI", "86 à 150 ch", E, 2013, 2018, src=["argus-tsi", "octavia3", "golf7"]),
            v("vw-20tsi", "1.8 et 2.0 TSI", "180 ou 190 ch", E, 2013, 2020, src=["troca", "a3-3"]),
            v("vw-16tdi", "1.6 TDI", "90, 110 ou 115 ch", D, 2013, 2020, src=["troca", "tdi16", "octavia3"]),
            v("vw-16tdi-105", "1.6 TDI", "105 ch", D, 2013, 2015, dit="Les avis divergent : « sans souci » pour Caradisiac sur l'Octavia, mais turbo et injecteurs cités sur la Golf.", src=["octaviac", "golf7c", "tdi16"]),
            v("vw-20tdi-184", "2.0 TDI RS", "184 ch", D, 2013, 2020, src=["octavia3", "tdi20"]),
            v("vw-gti", "RS essence", "220 à 245 ch", E, 2013, 2020, src=["octavia3"]),
            v("dsg7", "Boîte automatique DSG7 des petits moteurs", "", B, 2013, 2020)])],
    "kia-sportage": [
        g("Sportage V", 2021, None, "sportage-5", ["w-sportage"], [
            v("kia-hev", "1.6 hybride", "230 ch", H, 2021),
            v("kia-hev", "1.6 hybride rechargeable", "265 ch", H, 2022, None, dit="Intéressante si vous pouvez la recharger. La boîte est le point à essayer.", points=[("boite", "Blocages signalés."), ("huile", "Consommation à surveiller.")]),
            v("kia-na", "1.6 T-GDi", "150 à 180 ch", E, 2021),
            v("kia-mhev", "1.6 CRDi hybride léger", "136 ch", D, 2021, 2025)]),
        g("Sportage IV", 2016, 2021, "sportage-4", ["w-sportage"], [
            v("kia-tgdi", "1.6 T-GDi", "177 ch", E, 2016, 2021, top=True),
            v("kia-20", "2.0 CRDi", "136 ou 185 ch", D, 2016, 2021, top=True),
            v("kia-gdi", "1.6 GDi", "132 ch", E, 2016, 2021, src=["sportage4", "kia-autocadre"]),
            v("kia-17", "1.7 CRDi", "115 ou 141 ch", D, 2016, 2018),
            v("kia-mhev", "1.6 CRDi hybride léger", "115 ou 136 ch", D, 2018, 2021),
            v("dct7", "Boîte automatique DCT7", "", B, 2016, 2021)])],
    "tesla-model-3": [
        g("Model 3 restylée (Highland)", 2023, None, "model3-2", ["w-model3"], [
            v("tesla", "Propulsion et Grande Autonomie", "", L, 2023, None, dit="Même base, restylée. Le recul est encore court.")]),
        g("Model 3", 2019, 2023, "model3", ["w-model3"], [
            v("tesla", "Grande Autonomie", "", L, 2019, 2023, top=True, dit="La plus polyvalente. Faites contrôler freins et train avant.", points=[("batterie", "Garantie 8 ans ou 192 000 km.")]),
            v("tesla", "Standard Plus ou Propulsion", "", L, 2019, 2023, dit="Moins chère. Faites contrôler freins et train avant.", points=[("batterie", "Garantie 8 ans ou 160 000 km.")])])],
}
