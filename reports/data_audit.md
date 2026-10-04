# Transpo data audit

Source: `data/db_export/transpo_database.xlsx`  
Rows: Trips_Full=2299, New_Trips=172, total=2471  
Distinct trip ids: 411

## 1. Spelling variants (row counts, raw)

| Group | Counts |
|---|---|
| Nechipuzhoor/Nechiphuzhoor | nechipuzhoor=220, nechiphuzhoor=43 |
| Kanjirapally/Kanjirappally | kanjirapally=9, kanjirappally=24 |
| Mundakayam/Mundakkayam | mundakayam=9, mundakkayam=13 |
| Kattappana/Kattapana | kattappana=4, kattapana=4 |
| Ranni/Ranny | ranni=8, ranny=7 |
| Seethathodu/Seethathode | seethathodu=3, seethathode=2 |
| Thulapally/Thulapalli | thulapally=4, thulapalli=1 |
| Peermade/Peermedu | peermade=6, peermedu=7 |
| Vyttila/Vyttila Hub/Vytilla | vyttila=0, vyttila hub=69, vytilla=0 |
| Sivaparvathy/Sivaparvathi | sivaparvathy=0, sivaparvathi=0 |
| Sreelakshmi/Sree Lakshmi | sreelakshmi=0, sree lakshmi=0 |

Distinct raw stop names: 102

Stop names used in trips but missing from `Stops` sheet (7): ['Agali', 'Chottanikara', 'Teekoy', 'Thavalam', 'Thiruvankulam', 'Vadakkencherry', 'Vettikkal']

Stops sheet rows without lat/lon: 0 []

## 2. Rows with no time (need your input)

13 rows in 10 trips

| Trip | Stop | Operator | Source |
|---|---|---|---|
| trip_029 | Chottanikara | KSRTC | TF |
| trip_029 | Vettikkal | KSRTC | TF |
| trip_029 | Piravom | KSRTC | TF |
| trip_029 | Anchalpetty | KSRTC | TF |
| trip_141 | Ernakulam | St George | TF |
| trip_142 | Ernakulam | Kunnumel/Edens | TF |
| trip_143 | Ernakulam | KSRTC | TF |
| trip_144 | Ernakulam | Christin | TF |
| trip_145 | Ernakulam | KSRTC | TF |
| trip_146 | Ernakulam | Sree Lakshmi | TF |
| trip_147 | Ernakulam | St George | TF |
| trip_148 | Ernakulam | Christin | TF |
| trip_182 | Erumely | KSRTC | TF |

## 3. Time format and ordering

Rows whose time is not strict HH:MM: 0

Trips whose rows are NOT in ascending time order as stored: 0 []
(the prototype importer silently re-sorted these by time)

## 4. Exact duplicate trips

118 duplicate groups, 118 redundant trips.

Groups (keep first): trip_006/trip_183; trip_007/trip_184; trip_008/trip_185; trip_009/trip_186; trip_010/trip_187; trip_011/trip_188; trip_012/trip_189; trip_013/trip_190; trip_015/trip_192; trip_016/trip_193; trip_017/trip_194; trip_018/trip_195; trip_019/trip_196; trip_020/trip_197; trip_021/trip_198; trip_022/trip_199; trip_023/trip_200; trip_024/trip_201; trip_025/trip_202; trip_026/trip_203; trip_027/trip_204; trip_028/trip_205; trip_030/trip_207; trip_031/trip_208; trip_032/trip_209; trip_034/trip_211; trip_035/trip_212; trip_036/trip_213; trip_037/trip_214; trip_038/trip_215; trip_039/trip_216; trip_040/trip_217; trip_041/trip_218; trip_042/trip_219; trip_043/trip_220; trip_044/trip_221; trip_045/trip_222; trip_046/trip_223; trip_047/trip_224; trip_048/trip_225; trip_049/trip_226; trip_050/trip_227; trip_051/trip_228; trip_052/trip_229; trip_053/trip_230; trip_054/trip_231; trip_055/trip_232; trip_056/trip_233; trip_057/trip_234; trip_058/trip_235; trip_059/trip_236; trip_060/trip_237; trip_061/trip_238; trip_062/trip_239; trip_063/trip_240; trip_064/trip_241; trip_065/trip_242; trip_066/trip_243; trip_067/trip_244; trip_069/trip_246; trip_070/trip_247; trip_071/trip_248; trip_072/trip_249; trip_073/trip_250; trip_074/trip_251; trip_075/trip_252; trip_076/trip_253; trip_077/trip_254; trip_078/trip_255; trip_079/trip_256; trip_080/trip_257; trip_081/trip_258; trip_082/trip_259; trip_083/trip_260; trip_084/trip_261; trip_085/trip_262; trip_086/trip_263; trip_087/trip_264; trip_088/trip_265; trip_089/trip_266; trip_090/trip_267; trip_091/trip_268; trip_092/trip_269; trip_093/trip_270; trip_103/trip_328; trip_104/trip_329; trip_105/trip_330; trip_106/trip_331; trip_107/trip_332; trip_108/trip_333; trip_109/trip_334; trip_110/trip_335; trip_111/trip_336; trip_112/trip_337; trip_113/trip_338; trip_114/trip_339; trip_115/trip_340; trip_116/trip_341; trip_117/trip_342; trip_118/trip_343; trip_119/trip_344; trip_120/trip_345; trip_121/trip_346; trip_122/trip_347; trip_123/trip_348; trip_124/trip_349; trip_125/trip_350; trip_126/trip_351; trip_128/trip_353; trip_129/trip_354; trip_130/trip_355; trip_131/trip_356; trip_132/trip_357; trip_133/trip_358; trip_134/trip_359; trip_136/trip_361; trip_137/trip_362; trip_149/trip_377

Contains trip_002: True

## 5. Trips visiting a stop twice

39 trips

| Trip | Operator | Repeated stops |
|---|---|---|
| trip_003 | KSRTC | ponkunnamx2, erumelyx2, rannix2, seethathodux2 |
| trip_004 | KSRTC | ponkunnamx2, erumelyx2, rannix2, pathanamthittax2 |
| trip_005 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2 |
| trip_010 | St Thomas | ettumanoorx2, kottayamx2 |
| trip_014 | KSRTC | ponkunnamx2, erumelyx2, rannix2, seethathodux2 |
| trip_020 | KSRTC | ettumanoorx2, kottayamx2 |
| trip_024 | KSRTC | ettumanoorx2, kottayamx2 |
| trip_028 | KSRTC | ettumanoorx2, kottayamx2 |
| trip_053 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2 |
| trip_063 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2, peermadex2, kumilyx2 |
| trip_066 | Thusharam | ponkunnamx2, kanjirapallyx2, mundakayamx2, peermadex2, kumilyx2 |
| trip_069 | St Thomas | ettumanoorx2, kottayamx2 |
| trip_078 | KSRTC | ponkunnamx2, erumelyx2, rannix2 |
| trip_081 | KSRTC | bharananganamx2, erattupettax2, vagamonx2, elapparax2, kattappanax2 |
| trip_087 | KSRTC | bharananganamx2, erattupettax2, vagamonx2 |
| trip_101 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2, peermadex2, kumilyx2 |
| trip_104 | KSRTC | bharananganamx2, erattupettax2, vagamonx2, elapparax2, kattappanax2 |
| trip_111 | St George | erattupettax2 |
| trip_134 | St George | erattupettax2 |
| trip_135 | KSRTC | ponkunnamx2, erumelyx2 |
| trip_136 | Christin | erattupettax2 |
| trip_187 | St.Thomas | ettumanoorx2, kottayamx2 |
| trip_197 | KSRTC | ettumanoorx2, kottayamx2 |
| trip_201 | KSRTC | ettumanoorx2, kottayamx2 |
| trip_205 | KSRTC | ettumanoorx2, kottayamx2 |
| trip_206 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2, peermadex2, kumilyx2 |
| trip_230 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2 |
| trip_240 | KSRTC | ponkunnamx2, kanjirapallyx2, mundakayamx2, peermadex2, kumilyx2 |
| trip_243 | Thusharam | ponkunnamx2, kanjirapallyx2, mundakayamx2, peermadex2, kumilyx2 |
| trip_245 | KSRTC | ponkunnamx2, erumelyx2, thulapallyx2 |
| trip_246 | St Thomas | ettumanoorx2, kottayamx2 |
| trip_255 | KSRTC | ponkunnamx2, erumelyx2, rannix2 |
| trip_258 | KSRTC | bharananganamx2, erattupettax2, vagamonx2, elapparax2, kattappanax2 |
| trip_264 | KSRTC | bharananganamx2, erattupettax2, vagamonx2 |
| trip_329 | KSRTC | bharananganamx2, erattupettax2, vagamonx2, elapparax2, kattappanax2 |
| trip_336 | ST George | erattupettax2 |
| trip_359 | St George | erattupettax2 |
| trip_360 | KSRTC | ponkunnamx2, erumelyx2 |
| trip_361 | Christin | erattupettax2 |

## 6. Same-bus candidates (needs your decision)

Rule used to flag: same operator, distinct trips (after exact-dedupe), first-stop times within 10 min, and they share >=2 stops. Not merged.

70 candidate pairs

| A | B | Operator | A first time | B first time | min gap at common stop | common stops |
|---|---|---|---|---|---|---|
| trip_002 | trip_012 | KSRTC | 06:40 | 06:35 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_005 | trip_020 | KSRTC | 08:00 | 07:52 | 8 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_011 | trip_012 | KSRTC | 06:25 | 06:35 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_011 | trip_095 | KSRTC | 06:25 | 06:20 | 5 | koothattukulam, pala |
| trip_018 | trip_019 | St Rocky's | 07:35 | 07:45 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_020 | trip_100 | KSRTC | 07:52 | 07:45 | 7 | koothattukulam, pala |
| trip_020 | trip_101 | KSRTC | 07:52 | 07:50 | 2 | koothattukulam, pala |
| trip_021 | trip_022 | St Rocky's | 08:05 | 08:15 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_023 | trip_024 | KSRTC | 08:25 | 08:30 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_023 | trip_104 | KSRTC | 08:25 | 08:30 | 5 | koothattukulam, pala |
| trip_024 | trip_103 | KSRTC | 08:30 | 08:25 | 5 | koothattukulam, pala |
| trip_027 | trip_028 | KSRTC | 08:50 | 09:00 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_027 | trip_029 | KSRTC | 08:50 | 07:30 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_028 | trip_105 | KSRTC | 09:00 | 09:05 | 5 | koothattukulam, pala |
| trip_028 | trip_206 | KSRTC | 09:00 | 09:02 | 2 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_029 | trip_105 | KSRTC | 07:30 | 09:05 | 5 | koothattukulam, pala |
| trip_035 | trip_036 | KSRTC | 09:55 | 10:00 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_037 | trip_038 | St Rocky's | 10:05 | 10:15 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_049 | trip_050 | St Rocky's | 12:10 | 12:20 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_051 | trip_052 | St Rocky's | 12:40 | 12:42 | 2 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_055 | trip_057 | St Rocky's | 13:25 | 13:35 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_061 | trip_063 | KSRTC | 14:05 | 14:15 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_063 | trip_064 | KSRTC | 14:15 | 14:25 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_078 | trip_352 | KSRTC | 16:35 | 16:25 | 10 | koothattukulam, pala |
| trip_080 | trip_081 | KSRTC | 16:48 | 16:50 | 2 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_089 | trip_090 | KSRTC | 18:25 | 18:30 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_093 | trip_137 | KSRTC | 20:05 | 20:10 | 5 | koothattukulam, pala |
| trip_098 | trip_099 | Christuraj | 07:30 | 07:40 | 10 | koothattukulam, pala, uzhavoor, valavoor |
| trip_103 | trip_104 | KSRTC | 08:25 | 08:30 | 5 | koothattukulam, pala, uzhavoor, valavoor |
| trip_105 | trip_206 | KSRTC | 09:05 | 09:02 | 3 | koothattukulam, pala |
| trip_127 | trip_352 | KSRTC | 17:04 | 16:25 | 5 | pala, valavoor |
| trip_139 | trip_140 | KSRTC | 05:50 | 06:00 | 10 | elanji, ernakulam, monippally, pala, piravom, thrippunithura |
| trip_139 | trip_315 | KSRTC | 05:50 | 06:00 | 5 | elanji, ernakulam, monippally, pala, piravom, thrippunithura |
| trip_140 | trip_150 | KSRTC | 06:00 | 06:05 | 5 | ernakulam, pala, piravom, thrippunithura, vyttila |
| trip_140 | trip_272 | KSRTC | 06:00 | 05:50 | 10 | elanji, ernakulam, monippally, pala, piravom, thrippunithura |
| trip_140 | trip_273 | KSRTC | 06:00 | 05:55 | 5 | elanji, ernakulam, monippally, pala, piravom, thrippunithura |
| trip_143 | trip_153 | KSRTC | 07:20 | 07:25 | 5 | pala, piravom, thrippunithura, vyttila |
| trip_143 | trip_277 | KSRTC | 07:20 | 07:10 | 10 | pala, uzhavoor, valavoor |
| trip_149 | trip_178 | KSRTC | 17:05 | 16:55 | 5 | ernakulam, pala, piravom, thrippunithura, vyttila |
| trip_149 | trip_179 | KSRTC | 17:05 | 17:10 | 5 | ernakulam, pala, piravom, thrippunithura, vyttila |
| trip_151 | trip_388 | KSRTC | 06:55 | 07:05 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_152 | trip_153 | KSRTC | 07:15 | 07:25 | 10 | ernakulam, koothattukulam, nechiphuzhoor, pala, piravom, ram |
| trip_152 | trip_388 | KSRTC | 07:15 | 07:05 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_153 | trip_154 | KSRTC | 07:25 | 07:35 | 10 | ernakulam, koothattukulam, nechiphuzhoor, pala, piravom, ram |
| trip_153 | trip_277 | KSRTC | 07:25 | 07:10 | 10 | koothattukulam, pala |
| trip_154 | trip_155 | KSRTC | 07:35 | 07:45 | 10 | ernakulam, koothattukulam, nechiphuzhoor, pala, piravom, ram |
| trip_155 | trip_389 | KSRTC | 07:45 | 07:55 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_156 | trip_389 | KSRTC | 08:00 | 07:55 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_160 | trip_161 | KSRTC | 09:30 | 09:40 | 10 | ernakulam, koothattukulam, nechiphuzhoor, pala, piravom, ram |
| trip_170 | trip_367 | KSRTC | 13:40 | 13:55 | 10 | ernakulam, pala, piravom, thrippunithura, vyttila |
| trip_173 | trip_174 | KSRTC | 14:55 | 15:00 | 5 | ernakulam, koothattukulam, nechiphuzhoor, pala, piravom, ram |
| trip_175 | trip_390 | KSRTC | 15:25 | 15:40 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_176 | trip_390 | KSRTC | 15:45 | 15:40 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_177 | trip_374 | KSRTC | 16:10 | 16:25 | 10 | ernakulam, pala, piravom, thrippunithura, vyttila |
| trip_177 | trip_391 | KSRTC | 16:10 | 00:05 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_180 | trip_382 | KSRTC | 17:45 | 01:55 | 10 | ernakulam, pala, piravom, thrippunithura, vyttila |
| trip_181 | trip_182 | KSRTC | 18:15 | 00:05 | 10 | ernakulam, koothattukulam, nechiphuzhoor, pala, piravom, ram |
| trip_271 | trip_310 | KSRTC | 05:15 | 05:05 | 10 | elanji, ernakulam, koothattukulam, monippally, pala, piravom |
| trip_272 | trip_273 | KSRTC | 05:50 | 05:55 | 5 | elanji, ernakulam, koothattukulam, monippally, pala, piravom |
| trip_272 | trip_274 | KSRTC | 05:50 | 06:00 | 10 | elanji, ernakulam, koothattukulam, monippally, pala, piravom |
| trip_272 | trip_315 | KSRTC | 05:50 | 06:00 | 10 | elanji, ernakulam, koothattukulam, monippally, pala, piravom |
| trip_273 | trip_315 | KSRTC | 05:55 | 06:00 | 5 | elanji, ernakulam, koothattukulam, monippally, pala, piravom |
| trip_277 | trip_388 | KSRTC | 07:10 | 07:05 | 5 | koothattukulam, pala |
| trip_1011 | trip_1012 | St Rocky | 10:40 | 10:45 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_1013 | trip_1014 | St Rocky | 11:00 | 11:10 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_1016 | trip_1017 | St Rocky | 11:45 | 11:50 | 5 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_1018 | trip_1019 | St Rocky | 12:10 | 12:20 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_1019 | trip_1020 | St Rocky | 12:20 | 12:30 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_1023 | trip_1024 | St Rocky | 13:25 | 13:35 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |
| trip_1025 | trip_1026 | St Rocky | 14:05 | 14:15 | 10 | koothattukulam, nechiphuzhoor, pala, ramapuram |

## 7. Audit against your source lists (unique trips only, no merging)

| Check | Source | Excel unique | Missing | Extra | Doubled |
|---|---|---|---|---|---|
| Nechipuzhoor->Pala | 88 | 95 | 0 | 7 | 5 |
| Valavoor->Pala | 44 | 46 | 0 | 2 | 2 |
| Valavoor->away | 48 | 68 | 0 | 20 | 11 |
| Nechipuzhoor->away | 83 | 83 | 0 | 0 | 0 |

Details (+ = extra/doubled in Excel, - = missing from Excel):

- Nechipuzhoor->Pala 07:35: +2 [('trip_003', 'KSRTC'), ('trip_014', 'KSRTC'), ('trip_191', 'KSRTC')]
- Nechipuzhoor->Pala 08:10: +1 [('trip_004', 'KSRTC'), ('trip_017', 'KSRTC')]
- Nechipuzhoor->Pala 08:40: +1 [('trip_005', 'KSRTC')]
- Nechipuzhoor->Pala 09:42: +1 [('trip_029', 'KSRTC'), ('trip_206', 'KSRTC')]
- Nechipuzhoor->Pala 10:20: +1 [('trip_033', 'Sivaparvathy'), ('trip_210', 'Sivaparvathi')]
- Nechipuzhoor->Pala 15:45: +1 [('trip_068', 'KSRTC'), ('trip_245', 'KSRTC')]
- Valavoor->Pala 17:10: +1 [('trip_127', 'KSRTC'), ('trip_128', 'Kunnumell')]
- Valavoor->Pala 19:40: +1 [('trip_135', 'KSRTC'), ('trip_360', 'KSRTC')]
- Valavoor->away 05:20: +1 [('trip_310', 'KSRTC')]
- Valavoor->away 05:25: +2 [('trip_138', 'KSRTC'), ('trip_311', 'Christuraj')]
- Valavoor->away 05:30: +1 [('trip_271', 'KSRTC'), ('trip_312', 'Kuzhithottu')]
- Valavoor->away 05:50: +1 [('trip_313', 'Christuraj')]
- Valavoor->away 06:05: +1 [('trip_139', 'KSRTC'), ('trip_272', 'KSRTC')]
- Valavoor->away 06:10: +1 [('trip_273', 'KSRTC'), ('trip_314', 'St Mary')]
- Valavoor->away 06:15: +2 [('trip_140', 'KSRTC'), ('trip_274', 'KSRTC'), ('trip_315', 'KSRTC')]
- Valavoor->away 06:35: +1 [('trip_141', 'St George'), ('trip_275', 'St George')]
- Valavoor->away 06:45: +1 [('trip_316', 'Christuraj')]
- Valavoor->away 06:50: +1 [('trip_142', 'Kunnumel/Edens'), ('trip_276', 'Edens')]
- Valavoor->away 07:00: +1 [('trip_317', 'Christuraj')]
- Valavoor->away 07:20: +1 [('trip_318', 'Christuraj')]
- Valavoor->away 07:35: +1 [('trip_143', 'KSRTC')]
- Valavoor->away 08:30: +1 [('trip_144', 'Christin'), ('trip_281', 'Christin')]
- Valavoor->away 08:45: +1 [('trip_145', 'KSRTC'), ('trip_282', 'KSRTC'), ('trip_283', 'Christuraj')]
- Valavoor->away 08:55: +1 [('trip_146', 'Sree Lakshmi'), ('trip_284', 'Sreelakshmi')]
- Valavoor->away 13:45: +1 [('trip_147', 'St George'), ('trip_365', 'St George')]
- Valavoor->away 16:15: +1 [('trip_148', 'Christin'), ('trip_371', 'Christin')]

## 8. Pala-bound coverage (unique trips)

- ernakulam->pala: 3
- vyttila->pala: 4
- thrissur->pala: 0
- pala->ernakulam: 49
- pala->vyttila: 64
- pala->thrissur: 11

## 9. Specific items

trip_127 rows: IIIT Kottayam Gate 17:04, Valavoor 17:10, Pala 17:25

Gate stop spellings in data: ['IIIT Kottayam Gate']
Pala 08:40 -> Valavoor -> Gate bus present: False []
trip_388: Pala 07:05, Nechipuzhoor 07:20, Ramapuram 07:30, Koothattukulam 07:50, Muvattupuzha 08:10, Perumbavoor 08:35, Angamaly 09:05, Chalakudy 09:25, Thrissur 10:50, Kozhikode 15:05, Thamarassery 15:50, Adivaram 16:10, Vythiri 16:45, Kalpetta 17:05, Sultan Bathery 17:40

Fare sheet `trip_fares` rows: 0

## 10. Class/operator rule violations

KSRTC class counts: {'LS': 127, 'FP': 25, 'SF': 7}
Non-KSRTC trips not marked Private: 0 []
Distinct operators: ['Allons', 'Christin', 'Christuraj', 'Devamatha', 'Edens', 'KMS', 'KSRTC', 'Kunnumel/Edens', 'Kunnumell', 'Kuzhithottu', 'ST George', 'Sivaparvathi', 'Sivaparvathy', 'Sree Lakshmi', 'Sreelakshmi', 'St George', 'St Mary', 'St Rocky', "St Rocky's", 'St Thomas', 'St thomas', 'St.Thomas', 'Thusharam']

## 11. Confidence column

{'observed': 457, 'estimated': 2001, 'unknown': 5, 'nan': 8}
