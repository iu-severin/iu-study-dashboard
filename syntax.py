# Variable fix
test = 187
#Gültige Variable mit _
_test = 187
#Ungültige Variable: 1test
teststring = "Hallo " 
print(teststring)

#Variablen

test_variabel_nur_instantiert = set()
test_variabel_nur_instantiert.add(1)
bereits_gesetzt = {1,8,7}
mixed_ste = {"test",187}
mixed_ste.remove(187    )
mixed_ste.clear()


# Imutable set:
imutable_set = frozenset({1,8,7})

test_variabel_nur_instantiert.append("janice")
test_variabel_nur_instantiert.insert(0,"janice")
test_variabel_nur_instantiert.count()
test_variabel_nur_instantiert.index("janice")

# LISTE:

test = ["eden",1]
test.append("janice")


beispiels_tupel_nicht_bearbeitbar = ("eden",1)

# Dictionary 
test = {}
girls = {"eden": 1, "janice": 2}
girls["eden"] = 3

#NUmber types
testa = 187
test = 187.0
test = 0
test =-187
test = -18.0
test_potenz = 10e4
imaginäre_zahl = 1j
octal = 0o71
hexadezimal = 0x71

ts = int(1+0.5) #=1 schneidet ab

# String escaping:
teststring = 'Hallo welt, hier ein anführungszeichen \', backslash \\ und ein Zeilenumbruch \n'
testla = r'damit wit \n nicht als escaped ausgegeben'
mehrzeiligerstring = """hallo
janina
"""
lanege = len(teststring)
indx = mehrzeiligerstring.index("janina")
python_templating = "Hallo {teststring} und {mehrzeiligerstring}"
python_templating_formatiert = python_templating.format(teststring=teststring, mehrzeiligerstring=mehrzeiligerstring)
char_extract = teststring[0]
# VON WO BIS WOS
teil_nehmen = teststring[0:5]
zwischen_a_und_b_jedes_dritte = teststring[0:10:3]
string_join = " ".join(["hallo","janice"])
split = teststring.split(" ")
bis_zum_ende = teststring[5:]