
import json
import pandas as pd


######################################################
#               JSON_DICT CLASS                      #
######################################################


class json_dict:

    def __init__ (self , in_path):
        self.in_path = in_path

        with open(in_path, "r", encoding="utf-8") as file:
            dict = json.load(file)

        self.dict = dict


    # funzione per mandare a stampa eventuali informazioni relative al file json
    def __str__ (self):
        for key in self.dict:
            print (key)
            print (self.dict [key] ["colspecs_list"])
            print (self.dict [key] ["names"])
            print ()
        return ""


    # funzione per modificare il file json con il nuovo dizionario modificato
    def salva_json (self):
        with open(self.in_path, "w", encoding="utf-8") as file:
            json.dump(self.dict, file, ensure_ascii = False, indent = 4)


    # funzione per estrarre informazioni utili per la seguente apertur del file ascii
    def extract (self , key):
        return self.dict [key] ["colspecs_list"] , self.dict [key] ["names"]


    # funzione utile a creare nuove chiavi da un tracciato record strutturato in un dataframe di pandas
    def add_key_by_table (self , table , new_name_key):
        names = list (table ["Name"])
        table ["From"] = table ["From"] - 1
        colspecs_list = []

        def operate (row):
            colspecs_list.append ([row ["From"] , row ["To"]])

        table.apply (operate , axis = 1)
        self.dict [new_name_key] = {"colspecs_list": colspecs_list , "names": names , "maps": {}}



    # funzione per aggiungere una nuova chiave utile ad aprire un certo tipo di file
    def add_key_by_row (self , string_row , names , new_name_key , sep = ","):
        single_values = string_row.split (sep)

        len_values = []
        for value in single_values:
            len_values.append (len (value))

        colspecs_list = []
        start = 0
        for width in len_values:
            end = start + width
            colspecs_list.append ([start , end])
            start = end

        self.dict [new_name_key] = {"colspecs_list": colspecs_list , "names": names , "maps": {}}


    # funzione per rimuovere una chiave
    def remove_key (self , key):
        del self.dict [key]


    # Funzione per comprimere i nomi dei campi
    def compact_field (self , name_key):
        names = self.dict [name_key] ["names"]
        new_names = []

        for elem in names:
            column_list = elem.split (" ")
            i = 0
            while i < len (column_list):
                column_list [i] = column_list [i].capitalize ()
                i = i + 1

            new_column = "".join (column_list)
            new_names.append (new_column)
        self.dict [name_key] ["names"] = new_names
        
    
    def write_maps (self , maps_df: pd.DataFrame , name_key: str):
        dict_maps = {}
        
        for column in maps_df ["nome_colonna"].unique ():
            filtered_map = maps_df [maps_df ["nome_colonna"] == column]
            temp_dict = {}

            def write_dict (row):
                temp_dict [row ["chiave"]] = row ["valore"]

            filtered_map.apply (write_dict , axis = 1)
            dict_maps [column] = temp_dict
            
        self.dict [name_key] ["maps"] = dict_maps
      
  
    # definiamo una funzione in grado di restituire le mappe utili a decifrare tutte le colonne in maniera automatica
    def extract_maps (self , name_key: str):
        return self.dict [name_key] ["maps"]


######################################################
#               TYPE_DICT CLASS                      #
######################################################


# Definiamo una classe in grado di gestire dei dizionari che contengono il tipo di dato che ogni colonna di un dataframe deve 
# deve avere. In Questo modo posso andare ad assicurarmi che pandas legga le colonne con un certo tipo che vado a specificare
# espressamente all'interno del dizionario
class type_dict:
    
    # definiamo il costruttore. Al suo interno definiamo il dizionario che viene letto e la lista di chiavi dell'intero
    # dizionario. Definiamo anche l'algoritmo per aprire il file json contenente il dizionario 
    def __init__ (self , in_path: str):
        self.in_path = in_path
        
        with open (self.in_path , "r" , encoding = "utf-8") as file:
            dict = json.load (file)
            self.dict = dict
        
        self.list_keys = [key for key in self.dict]

    def __str__ (self):
        for key in self.dict:
            print (key)
            for elem in self.dict [key]:
                print (f"{elem}: {self.dict [key] [elem]}")
            print ()
        return ""

    def add_mod_key (self , name_key: str , type_map: dict):
        self.dict [name_key] = type_map 
        
        
    # definiamo una funzione per eliminare
    def delate_key (self , name_key: str):
        del self.dict [name_key]


    # definiamo una funzione per estrarre i singoli dizionari contententi i tipi delle colonne da leggere
    def extract (self , name_key: str):
        result_dict = {}
        for column in self.dict [name_key]:
            
            if self.dict [name_key] [column] in ["float64" , "float32" , "float16" , "float8"]:
                result_dict [column] = lambda x: float (x)
                
            if self.dict [name_key] [column] in ["int64" , "int32" , "int16" , "int8"]:
                result_dict [column] = lambda x: int (x)
            
            if self.dict [name_key] [column] == "object":
                result_dict [column] = lambda x: str (x)
                
        return result_dict
                
    
        
    
    # definiamo una funzione che serve a salvare il file json
    def salva_json (self):
        with open (self.in_path , "w" , encoding = "utf-8") as file:
            json.dump (self.dict , file , ensure_ascii = False , indent = 4)




######################################################
#                 ALTRE FUNZIONI                     #
######################################################



# conversione di tutte le colonne riportanti date in formato datetime di pandas
def date_correction (df: pd.DataFrame , data_columns: list , format):
    for column in data_columns:
        df [column] = pd.to_datetime (df [column] , format = format)
        df [column] = df [column].dt.strftime ("%d/%m/%Y")


# conversione di tutte le colonne riportanti un orario nel giusto formato
def hour_correction (df: pd.DataFrame , hour_columns: list):
    hour_columns = [elem for elem in df.columns if "Ora" in elem]
    for column in hour_columns:
        df [column] = (df [column].str [0:2] + ":" +
                                 df [column].str [2:4])


def parse_text (in_path: str , specs: list , names: list):
    dict_gen = {}
    for name in names:
        dict_gen [name] = []

    with open (in_path , encoding = "Latin-1") as file:
        for line in file:
            for j , name in enumerate (names):
                dict_gen [name].append (line [specs [j][0] : specs [j][1]])
                
    return dict_gen










