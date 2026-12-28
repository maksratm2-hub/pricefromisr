// Цены с сайтов магазинов. В каждой стране: [обычная цена, цена сейчас, дата проверки если не 28.12.2026].
// Венгрия в форинтах (если четвёртым не указано EUR), Израиль в шекелях, остальные в евро. null = не удалось прочитать.
window.PRICES = {
  checked: "28.12.2026",
  rates: { EUR: 3.5323, HUF: 0.0096622, date: "24.12.2026" },
  items: [
    { shop: "zara", code: "03046317", type: "coat", name: "Тренч с поясом, водоотталкивающий", p: { IL: [529, 317], AT: [89.95, 59.99], HU: [35995, 19995], IT: [89.95, 89.95], GR: [79.95, 79.95] } },
    { shop: "zara", code: "00518241", type: "coat", name: "Тренч ZW Collection с поясом", p: { IL: [529, 317], AT: [89.95, 59.99], HU: [35995, 19995], IT: [89.95, 89.95], GR: [79.95, 79.95] } },
    { shop: "zara", code: "02949756", type: "coat", name: "Двубортное пальто с поясом, с шерстью", p: { IL: [599, 599], AT: [99.95, 99.95], HU: [39995, 39995], IT: [99.95, 99.95], GR: [89.95, 89.95] } },
    { shop: "zara", code: "04365460", type: "jeans", name: "Джинсы Straight Relaxed, чёрные", p: { IL: [259, 155], AT: [49.95, 25.99], HU: [10195, 7995], IT: [49.95, 49.95], GR: [39.95, 39.95] } },
    { shop: "zara", code: "09598326", type: "knit", name: "Вязаное поло, хлопок с шерстью", p: { IL: [329, 197], AT: [59.95, 29.99], HU: [12595, 10995], IT: [59.95, 59.95], GR: [49.95, 49.95] } },
    { shop: "hm", code: "0685816053", type: "tee", name: "Футболка Regular Fit, серый меланж", p: { IL: [39.9, 39.9], AT: [6.99, 6.99], HU: [2295, 2295], IT: [6.99, 6.99], GR: [4.99, 4.99] } },
    { shop: "hm", code: "1008549006", type: "jeans", name: "Джинсы Straight Regular, чёрные", p: { IL: [159, 64.5], AT: [29.99, 23.99], HU: [9295, 3995, "21.12.2026"], IT: [32.99, 32.99, "25.12.2026"], GR: null } },
    { shop: "hm", code: "0970819001", type: "hoodie", name: "Худи, чёрное", p: { IL: [99.9, 99.9, "21.12.2026"], AT: [19.99, 19.99, "09.11.2026"], HU: [7995, 7995, "15.12.2026"], IT: [19.99, 19.99, "02.11.2026"], GR: [19.99, 19.99] } },
    { shop: "hm", code: "1371104003", type: "shirt", name: "Рубашка-куртка из фетра, тёмно-серая", p: { IL: [149, 149], AT: [29.99, 29.99], HU: [12495, 12495], IT: [29.99, 29.99], GR: [29.99, 29.99] } },
    { shop: "hm", code: "1365191002", type: "shirt", name: "Рубашка-куртка из твила, серо-бежевая", p: { IL: [199, 199], AT: [39.99, 39.99], HU: [16495, 16495], IT: [39.99, 39.99], GR: [39.99, 39.99] } },
    { shop: "hm", code: "1371077001", type: "shirt", name: "Рубашка-куртка из вельвета, тёмно-серая", p: { IL: [279, 279], AT: [49.99, 49.99], HU: [20995, 20995], IT: [49.99, 49.99], GR: [49.99, 49.99] } },
    { shop: "md", code: "03682582", type: "coat", name: "Тренч, 100% шерсть", p: { IL: [1895, 899], AT: [320, 160], HU: [109995, 54995], IT: [300, 300], GR: [249, 249] } },
    { shop: "md", code: "03253415", type: "coat", name: "Длинный тренч оверсайз, 100% хлопок", p: { IL: [1495, 729], AT: [250, 120], HU: [89995, 44995], IT: [250, 250], GR: [199, 199] } },
    { shop: "md", code: "03143407", type: "coat", name: "Длинная стёганая парка с капюшоном", p: { IL: [1049, 679], AT: [200, 140], HU: [69995, 54995], IT: [190, 190], GR: [159, 159] } },
    { shop: "md", code: "03242407", type: "coat", name: "Тренч с лацканами, тёмно-синий", p: { IL: [999, 679], AT: [190, 140], HU: [65995, 49995], IT: [170, 170], GR: [149, 149] } },
    { shop: "md", code: "03246410", type: "coat", name: "Тренч из технической ткани", p: { IL: [999, 499], AT: [190, 90], HU: [65995, 31995], IT: [170, 170], GR: [149, 149] } },
    { shop: "md", code: "05810577", type: "knit", name: "Полосатый свитер с шерстью", p: { IL: [329, 229], AT: [60, 35], HU: [22995, 10995], IT: [40, 40], GR: [59.95, 29.95] } },
    { shop: "fl", code: "CW2288-111", type: "shoe", name: "Nike Air Force 1 '07, белые", sku: "314101996404", u: { IL: "https://footlocker.co.il/products/air-force-1-07-wht-wht", GR: "https://www.footlocker.gr/en/men/shoes/sneakers/nike-c-nk-af1-lo_1202528/" }, p: { IL: [559.9, 559.9], AT: null, HU: [47990, 47990], IT: null, GR: [119.99, 119.99] } },
    { shop: "fl", code: "CW2288-001", type: "shoe", name: "Nike Air Force 1 '07, чёрные", sku: "314101995604", u: { IL: "https://footlocker.co.il/products/air-force-1-70-blk", GR: "https://www.footlocker.gr/en/men/shoes/sneakers/nike-c-nk-af1-lo-core_1202184/" }, p: { IL: [559.9, 559.9], AT: null, HU: [47990, 47990], IT: null, GR: [119.99, 119.99] } },
    { shop: "fl", code: "B75806", type: "shoe", name: "adidas Samba OG, белые", sku: "314310389904", u: { IL: "https://footlocker.co.il/products/samba-og-12", GR: "https://www.footlocker.gr/en/men/shoes/sneakers/adidas-2-c-adi-samba-og_1232113/" }, p: { IL: [519.9, 519.9, "16.12.2026"], AT: null, HU: [46990, 46990], IT: null, GR: [119.99, 119.99] } },
    { shop: "fl", code: "B75807", type: "shoe", name: "adidas Samba OG, чёрные", u: { IL: "https://footlocker.co.il/products/samba-og-11", GR: "https://www.footlocker.gr/en/adidas-samba/" }, p: { IL: [519.9, 311.94, "17.12.2026"], AT: null, HU: null, IT: null, GR: [119.99, 119.99] } },
    { shop: "fl", code: "MR530AA", type: "shoe", name: "New Balance 530, бежевые", u: { IL: "https://footlocker.co.il/products/mr530aa", GR: "https://www.footlocker.gr/en/new-balance-530/" }, p: { IL: [689, 482.3, "27.12.2026"], AT: null, HU: null, IT: null, GR: [119.99, 119.99, "08.10.2026"] } },
    { shop: "nike", code: "CW2288-111", type: "shoe", name: "Air Force 1 '07, белые", p: { IL: [499.9, 499.9], AT: [119.99, 119.99], HU: [119.99, 119.99, , "EUR"], IT: [119.99, 119.99], GR: [119.99, 119.99] } },
    { shop: "nike", code: "CW2288-001", type: "shoe", name: "Air Force 1 '07, чёрные", p: { IL: [499.9, 499.9], AT: [119.99, 119.99], HU: [119.99, 119.99, , "EUR"], IT: [119.99, 119.99], GR: [119.99, 119.99] } },
    { shop: "adi", code: "B75806", type: "shoe", name: "Samba OG, белые", p: { IL: [499.9, 499.9], AT: null, HU: [43990, 43990], IT: null, GR: null } },
    { shop: "x", brand: "Mango", code: "mango_27031301", type: "coat", name: "Пальто из шерсти Manteco с поясом, зелёное", link: "https://shop.mango.com/il/en/p/women/coats/coats/manteco-wool-coat-with-belt/27031301/43/00", p: { IL: [1059.9, 1059.9], AT: null, HU: [65995, 39995], IT: null, GR: [159.99, 159.99] } }
  ]
};
