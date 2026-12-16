# Product catalog DSL: code|name|brand|pack|printed_mrp_inr|speed(1-5)[|opt=val;opt=val]
# MRP values are illustrative price points (judgment), NOT verified pack prices.
CATS = {
 # code: (category, storage, packaging, shelf_days, keep_away, damage, gst, margin_lo, margin_hi, season_pattern)
 'A': ('Atta and Flour','dry','packed',150,'away from moisture and pests','low',None,8,12,'flat'),
 'B': ('Rice and Grains','dry','packed',365,'away from moisture and pests','low',None,8,12,'flat'),
 'C': ('Pulses','dry','packed',365,'away from moisture and pests','low',None,8,13,'flat'),
 'D': ('Sugar, Salt and Jaggery','dry','packed',730,'away from moisture','low',None,6,10,'flat'),
 'E': ('Edible Oil','dry','packed',270,'away from sunlight and heat','medium',5.0,4,8,'festival'),
 'F': ('Ghee and Butter','dry','packed',270,'away from heat','medium',5.0,6,10,'winter'),
 'G': ('Spices and Masala','dry','packed',365,'away from moisture and strong smells','low',None,15,25,'festival'),
 'H': ('Tea, Coffee and Health Drinks','dry','packed',450,'away from moisture and strong smells','low',None,10,16,'winter'),
 'I': ('Biscuits and Cookies','dry','packed',180,'away from moisture and heavy loads','medium',5.0,10,16,'monsoon'),
 'J': ('Namkeen and Snacks','dry','packed',120,'away from moisture and heavy loads','high',None,14,22,'monsoon'),
 'K': ('Noodles and Pasta','dry','packed',300,'away from moisture','medium',5.0,10,16,'monsoon'),
 'L': ('Soft Drinks and Juices','dry','packed',240,'away from sunlight and heat','medium',None,8,14,'summer'),
 'M': ('Sweets and Confectionery','cool_dry','packed',270,'away from heat and sunlight','medium',None,12,22,'festival'),
 'N': ('Dairy','cold','packed',15,'keep chilled; away from other strong smells','medium',None,4,10,'dairy'),
 'O': ('Eggs','cool_dry','open',21,'away from heat; keep upright','high',None,8,12,'eggs'),
 'P': ('Bread and Bakery','cool_dry','packed',5,'away from heat and moisture','high',None,10,15,'flat'),
 'Q': ('Frozen Food','cold','packed',180,'keep frozen; avoid thaw cycles','medium',None,12,20,'summer'),
 'R': ('Fresh Produce','cool_dry','loose',7,'away from sunlight; keep ventilated','high',0.0,20,35,'fresh'),
 'S': ('Personal Care','dry','packed',730,'away from heat','low',None,12,22,'flat'),
 'T': ('Home Care','dry','packed',730,'away from food items and heat','medium',None,10,18,'flat'),
 'U': ('General Items','dry','packed',1095,'away from moisture and open flames','low',None,15,25,'flat'),
}
RAW = """
A|Whole Wheat Atta|Aashirvaad|5 kg|295|5
A|Whole Wheat Atta|Aashirvaad|10 kg|565|4
A|Chakki Fresh Atta|Pillsbury|5 kg|270|3
A|Whole Wheat Atta|Annapurna|5 kg|255|4
A|Multigrain Atta|Aashirvaad|1 kg|78|2
A|Maida|Rajdhani|1 kg|52|3
A|Besan|Rajdhani|500 g|68|4
A|Besan|Tata Sampann|500 g|74|3
A|Sooji (Rava)|Rajdhani|500 g|40|3
A|Chakki Atta Sack|Balaji Chakki|10 kg|430|4|pkg=loose
B|Basmati Rice|India Gate|5 kg|650|4
B|Basmati Rice Classic|Daawat|1 kg|165|5
B|Basmati Rice Rozana|Daawat|5 kg|480|4
B|Sona Masoori Rice|Fortune|5 kg|395|4
B|Regular Rice Sack|Kisan Gold|25 kg|1450|3|pkg=loose
B|Poha Thick|Tata Sampann|500 g|48|3
B|Daliya|Rajdhani|500 g|42|2
B|Sabudana|Rajdhani|500 g|60|2
B|Murmura (Puffed Rice)|Kisan Gold|500 g|45|2
B|Brown Rice|24 Mantra|1 kg|140|1
C|Toor Dal|Tata Sampann|1 kg|205|5
C|Moong Dal Washed|Tata Sampann|1 kg|165|4
C|Chana Dal|Rajdhani|1 kg|120|5
C|Masoor Dal|Rajdhani|1 kg|112|4
C|Urad Dal Washed|Tata Sampann|1 kg|190|3
C|Rajma Chitra|Rajdhani|1 kg|170|3
C|Kabuli Chana|Rajdhani|1 kg|165|4
C|Black Chana|Rajdhani|1 kg|120|3
C|Moong Whole|Rajdhani|1 kg|142|3
C|Soya Chunks|Nutrela|200 g|55|4
D|Sugar|Kisan Gold|5 kg|240|5|gst=5
D|Sugar|Madhur|1 kg|56|5|gst=5
D|Iodised Salt|Tata Salt|1 kg|30|5
D|Iodised Salt|Annapurna|1 kg|26|4
D|Rock Salt (Sendha Namak)|Rajdhani|1 kg|64|2
D|Jaggery Powder|Madhur|500 g|95|2
D|Brown Sugar|Madhur|500 g|68|1|gst=5
E|Refined Soyabean Oil Pouch|Fortune|1 L|152|5
E|Sunlite Refined Sunflower Oil Pouch|Fortune|1 L|168|5
E|Kachi Ghani Mustard Oil Bottle|Fortune|1 L|182|5
E|Kachi Ghani Mustard Oil Bottle|Patanjali|1 L|178|4
E|Refined Sunflower Oil|Saffola Gold|1 L|215|3
E|Refined Soyabean Oil|Dhara|1 L|150|3
E|Refined Oil Jar|Fortune|5 L|790|4
E|Mustard Oil Jar|Fortune|5 L|880|3
E|Groundnut Oil|Fortune|1 L|225|2
E|Olive Oil|Figaro|250 ml|310|1
E|Coconut Oil|Parachute|500 ml|235|3
E|Vanaspati|Dalda|1 kg|175|3
F|Cow Ghee|Amul|500 ml|340|5
F|Cow Ghee|Amul|1 L|660|4
F|Cow Ghee|Mother Dairy|500 ml|335|4
F|Pure Ghee|Patanjali|1 L|620|3
F|Butter Pasteurised|Amul|500 g|285|5|storage=cold;shelf=180
F|Butter Pasteurised|Amul|100 g|58|5|storage=cold;shelf=180
G|Turmeric Powder|Catch|200 g|82|5
G|Haldi Powder|Everest|100 g|42|5
G|Red Chilli Powder|Everest|100 g|66|5
G|Coriander Powder|Everest|100 g|38|5
G|Garam Masala|Everest|50 g|58|5
G|Kitchen King Masala|MDH|100 g|82|4
G|Chana Masala|MDH|100 g|72|4
G|Pav Bhaji Masala|Everest|100 g|75|4
G|Cumin Seeds (Jeera)|Tata Sampann|100 g|68|4
G|Black Pepper|Catch|50 g|92|2
G|Mustard Seeds (Rai)|Tata Sampann|100 g|28|3
G|Hing (Asafoetida)|LG|50 g|122|3
G|Biryani Masala|Everest|50 g|62|3
G|Red Chilli Whole|Tata Sampann|100 g|55|2
H|Tata Tea Gold|Tata Tea|500 g|290|5
H|Red Label Tea|Brooke Bond|500 g|262|5
H|Tata Tea Premium|Tata Tea|250 g|138|5
H|Taj Mahal Tea|Brooke Bond|250 g|188|3
H|Premium Leaf Tea|Wagh Bakri|250 g|142|3
H|Tata Tea Agni|Tata Tea|100 g|38|4
H|Green Tea Bags|Lipton|25 bags|165|2
H|Instant Coffee Classic|Nescafe|50 g|172|4|storage=humidity_controlled;gst=5
H|Instant Coffee|Bru|100 g|318|3|storage=humidity_controlled;gst=5
H|Health Drink Chocolate|Bournvita|500 g|292|4
H|Health Drink Classic|Horlicks|500 g|286|4
I|Parle-G Glucose|Parle|55 g|5|5
I|Parle-G Glucose|Parle|100 g|10|5
I|Parle-G Gold|Parle|250 g|40|3
I|Good Day Cashew|Britannia|75 g|20|5
I|Good Day Butter|Britannia|200 g|40|4
I|Marie Gold|Britannia|250 g|40|4
I|Hide and Seek Choco Chip|Parle|100 g|40|3
I|Monaco Salted|Parle|150 g|30|4
I|Krackjack|Parle|100 g|20|4
I|Oreo Vanilla|Cadbury|120 g|40|4
I|Bourbon Chocolate|Britannia|110 g|35|4
I|Little Hearts|Britannia|40 g|10|3
I|Digestive Biscuits|McVitie's|250 g|70|2
I|Toastea Rusk|Britannia|200 g|55|3
I|Nice Time Coconut|Britannia|150 g|30|3
J|Aloo Bhujia|Haldiram's|400 g|118|4|gst=5
J|Aloo Bhujia|Haldiram's|150 g|45|5|gst=5
J|Moong Dal Namkeen|Haldiram's|150 g|45|4|gst=5
J|Bikaneri Bhujia|Bikaji|200 g|60|4|gst=5
J|Classic Salted Chips|Lay's|52 g|20|5
J|Magic Masala Chips|Lay's|52 g|20|5
J|Masala Munch|Kurkure|90 g|20|5
J|Mad Angles Achaari Masti|Bingo|66 g|20|4
J|Simply Salted Chips|Balaji Wafers|50 g|20|4
J|Moong Papad|Lijjat|200 g|80|3|storage=humidity_controlled;pkg=packed
J|Namkeen Mixture|Haldiram's|200 g|60|4|gst=5
J|Khatta Meetha|Haldiram's|150 g|45|3|gst=5
J|Roasted Chana Namkeen|Shree Balaji Namkeen|250 g|60|3|gst=5
J|Sev Bhujia Loose Pack|Shree Balaji Namkeen|500 g|120|3|gst=5;pkg=loose
J|Salted Peanuts|Haldiram's|200 g|50|3|gst=5
K|Masala Noodles|Maggi|70 g|15|5
K|Masala Noodles Family Pack|Maggi|280 g|62|4
K|Atta Noodles|Maggi|290 g|78|3
K|Magic Masala Noodles|Yippee|60 g|14|4
K|Hakka Noodles|Ching's Secret|150 g|45|3
K|Macaroni|Weikfield|400 g|85|2
K|Cuppa Mania Noodles|Maggi|70 g|50|3
K|Roasted Vermicelli|Bambino|400 g|55|3
L|Cola Bottle|Coca-Cola|750 ml|40|5|gst=40
L|Cola Bottle|Coca-Cola|2.25 L|100|4|gst=40
L|Thums Up Bottle|Thums Up|750 ml|40|5|gst=40
L|Sprite Bottle|Sprite|750 ml|40|4|gst=40
L|Pepsi Bottle|Pepsi|750 ml|40|4|gst=40
L|Maaza Mango Drink|Maaza|600 ml|40|4
L|Fruit Power Mixed Juice|Real|1 L|120|4|gst=5
L|Orange Juice|Tropicana|1 L|125|3|gst=5
L|Aam Panna Drink|Paper Boat|250 ml|30|3
L|Energy Drink|Red Bull|250 ml|125|2|gst=40
L|Energy Drink|Sting|250 ml|20|4|gst=40
L|Packaged Drinking Water|Bisleri|1 L|20|5
L|Rose Sharbat|Rooh Afza|750 ml|165|3
L|Glucose Energy Powder|Glucon-D|450 g|148|3
M|Dairy Milk Chocolate|Cadbury|13 g|10|5|gst=5
M|Dairy Milk Chocolate|Cadbury|50 g|45|4|gst=5
M|Dairy Milk Silk|Cadbury|60 g|80|3|gst=5
M|5 Star Chocolate|Cadbury|22 g|10|4|gst=5
M|KitKat 4 Finger|Nestle|37 g|20|4|gst=5
M|Munch Wafer|Nestle|23 g|10|4|gst=5
M|Mixed Fruit Jam|Kissan|500 g|165|3|gst=5
M|Honey|Dabur|500 g|215|3
M|Gulab Jamun Tin|Haldiram's|1 kg|245|3|storage=dry
M|Rasgulla Tin|Haldiram's|1 kg|245|3|storage=dry
M|Soan Papdi|Haldiram's|250 g|110|3
M|Kaju Katli Box|Haldiram's|250 g|330|2
N|Toned Milk Pouch|Mother Dairy|500 ml|29|5|shelf=2
N|Full Cream Milk Pouch|Amul Gold|500 ml|36|4|shelf=2
N|UHT Milk Tetra|Amul|1 L|80|4|shelf=120;storage=cool_dry;gst=0
N|Dahi Cup|Amul Masti|400 g|40|4|shelf=10
N|Curd Pouch|Mother Dairy|1 kg|88|4|shelf=8
N|Paneer|Amul|200 g|95|4|shelf=15;gst=0
N|Processed Cheese Slices|Amul|200 g|150|3|shelf=180;gst=5
N|Buttermilk|Amul Masti|200 ml|15|3|shelf=20
N|Lassi Cup|Amul|200 ml|25|3|shelf=20
N|Dairy Whitener Milk Powder|Amulya|500 g|290|3|shelf=240;storage=humidity_controlled
O|Eggs Tray|Local Farm Pack|30 pcs|210|5|
O|Eggs Dozen|Local Farm Pack|12 pcs|90|5|
O|Brown Eggs|Eggoz|6 pcs|72|3|pkg=packed
P|White Bread|Britannia|400 g|45|5|shelf=5
P|Brown Bread|Britannia|400 g|52|4|shelf=5
P|White Bread|Harvest Gold|400 g|45|4|shelf=5
P|Fruit Cake Slice|Britannia Winkin' Cow|55 g|20|3|shelf=21;gst=5
P|Pav|Shree Bakers|6 pcs|20|4|shelf=2;pkg=open
P|Fresh Roti Pack|Roti Wala|6 pcs|36|3|shelf=3;gst=0
Q|Green Peas Frozen|Safal|500 g|95|3
Q|French Fries|McCain|420 g|160|3
Q|Aloo Tikki|McCain|420 g|175|3
Q|Veg Nuggets|McCain|400 g|210|2
Q|Malabar Paratha|Kawan|5 pcs|100|3|gst=0
Q|Ice Cream Cup Vanilla|Amul|100 ml|25|5|gst=5;shelf=270
Q|Ice Cream Family Pack|Kwality Wall's|700 ml|240|3|gst=5;shelf=270
Q|Kulfi Stick|Amul|60 ml|25|4|gst=5;shelf=270
R|Potato|Loose|1 kg|30|5|shelf=30
R|Onion|Loose|1 kg|36|5|shelf=45
R|Tomato|Loose|1 kg|42|5|shelf=7
R|Green Chilli|Loose|1 kg|90|4|shelf=6
R|Ginger|Loose|1 kg|150|3|shelf=21
R|Garlic|Loose|1 kg|220|3|shelf=45
R|Lemon|Loose|1 kg|100|3|shelf=14
R|Cauliflower|Loose|1 kg|50|3|shelf=6
R|Cabbage|Loose|1 kg|35|3|shelf=10
R|Carrot|Loose|1 kg|48|3|shelf=12
R|Capsicum|Loose|1 kg|70|3|shelf=7
R|Cucumber|Loose|1 kg|40|3|shelf=7
R|Spinach|Loose|1 bunch|15|3|shelf=3;storage=cold
R|Banana|Loose|1 dozen|60|4|shelf=5
R|Apple|Loose|1 kg|160|2|shelf=25;storage=cold
S|Soft Touch Soap|Lux|100 g|40|4|gst=5
S|Total Soap|Lifebuoy|100 g|36|5|gst=5
S|Original Soap|Dettol|75 g|42|4|gst=5
S|Cream Beauty Bar|Dove|100 g|80|3|gst=5
S|Anti-Dandruff Shampoo|Head and Shoulders|180 ml|190|3|gst=5
S|Strong and Long Shampoo|Clinic Plus|340 ml|230|3|gst=5
S|Strong Teeth Toothpaste|Colgate|200 g|120|5|gst=5
S|Strong Teeth Toothpaste|Colgate|100 g|62|5|gst=5
S|Ever Fresh Toothpaste|Close Up|150 g|95|3|gst=5
S|Coconut Hair Oil|Parachute|200 ml|98|4|gst=5
S|Amla Hair Oil|Dabur|200 ml|105|3|gst=5
S|Dreamflower Talcum Powder|Pond's|100 g|85|3|gst=5
S|Fairness Cream|Glow and Lovely|50 g|85|3
S|Ultra Clean Sanitary Pads XL|Whisper|15 pads|190|3|gst=0
T|Easy Wash Detergent Powder|Surf Excel|1 kg|135|5
T|Easy Wash Detergent Powder|Surf Excel|500 g|68|4
T|Active Detergent Powder|Wheel|1 kg|85|5
T|Plus Detergent Powder|Tide|1 kg|110|4
T|Advanced Detergent Bar|Rin|250 g|22|4
T|Dishwash Bar|Vim|155 g|10|5
T|Dishwash Liquid|Vim|500 ml|105|3
T|Toilet Cleaner|Harpic|500 ml|98|4
T|Floor Cleaner|Lizol|975 ml|215|3
T|Glass Cleaner|Colin|500 ml|110|2
T|Liquid Mosquito Refill|Good Knight|45 ml|80|4
T|Liquid Mosquito Refill|All Out|45 ml|85|4
U|Safety Matches Pack of 10|Homelite|10 boxes|22|5
U|Agarbatti|Cycle Pure|20 sticks|10|5
U|Camphor Tablets|Cycle Pure|10 tablets|20|3
U|Candles Pack of 6|Shree Pooja|6 pcs|30|3
U|Aluminium Foil|Wrap Fresh|9 m|75|2
U|Garbage Bags Medium|Clean Home|30 pcs|90|3
U|AA Batteries Pack of 4|Eveready|4 cells|80|3
U|Toothpicks|Shree Pooja|100 pcs|10|2
"""
def parse():
    out=[]
    for line in RAW.strip().splitlines():
        p=line.split('|')
        code,name,brand,pack,mrp,speed=p[:6]
        opts={}
        if len(p)>6 and p[6].strip():
            for kv in p[6].split(';'):
                k,v=kv.split('='); opts[k.strip()]=v.strip()
        out.append(dict(code=code,name=name,brand=brand,pack=pack,mrp=float(mrp),speed=int(speed),opts=opts))
    return out
if __name__=='__main__':
    ps=parse(); print(len(ps))
    from collections import Counter
    print(Counter(p['code'] for p in ps))
