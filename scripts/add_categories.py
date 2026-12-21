from pathlib import Path
p=Path("project/UmitStokKar/app/src/main/java/com/umit/stokkar/MainActivity.kt")
s=p.read_text()
s=s.replace('import androidx.compose.foundation.lazy.LazyColumn\n', 'import androidx.compose.foundation.lazy.LazyColumn\nimport androidx.compose.foundation.lazy.LazyRow\n')
s=s.replace('data class StockItem(val id: Long, val name: String, val quantity: Int, val buy: Double, val sell: Double, val photo: String?)', 'data class StockItem(val id: Long, val name: String, val quantity: Int, val buy: Double, val sell: Double, val photo: String?, val category: String = "Genel")')
start=s.index('class StockDb(ctx: Context)')
end=s.index('\n\nclass MainActivity', start)
s=s[:start]+'''class StockDb(ctx: Context) : SQLiteOpenHelper(ctx, "umit_stock.db", null, 2) {
    override fun onCreate(db: SQLiteDatabase) {
        db.execSQL("CREATE TABLE products(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, quantity INTEGER NOT NULL, buy REAL NOT NULL, sell REAL NOT NULL, photo TEXT, category TEXT NOT NULL DEFAULT 'Genel')")
        db.execSQL("CREATE TABLE categories(name TEXT PRIMARY KEY NOT NULL)")
        db.execSQL("INSERT INTO categories(name) VALUES('Genel')")
    }
    override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) {
        if (oldVersion < 2) {
            db.execSQL("ALTER TABLE products ADD COLUMN category TEXT NOT NULL DEFAULT 'Genel'")
            db.execSQL("CREATE TABLE IF NOT EXISTS categories(name TEXT PRIMARY KEY NOT NULL)")
            db.execSQL("INSERT OR IGNORE INTO categories(name) VALUES('Genel')")
        }
    }
    fun all(): List<StockItem> { val out= mutableListOf<StockItem>(); readableDatabase.rawQuery("SELECT id,name,quantity,buy,sell,photo,category FROM products ORDER BY name COLLATE NOCASE", null).use { c -> while(c.moveToNext()) out += StockItem(c.getLong(0),c.getString(1),c.getInt(2),c.getDouble(3),c.getDouble(4),if(c.isNull(5)) null else c.getString(5),c.getString(6)) }; return out }
    fun categories(): List<String> { val out= mutableListOf<String>(); readableDatabase.rawQuery("SELECT name FROM categories ORDER BY name COLLATE NOCASE",null).use { c -> while(c.moveToNext()) out += c.getString(0) }; return out }
    fun addCategory(name: String) { writableDatabase.execSQL("INSERT OR IGNORE INTO categories(name) VALUES(?)",arrayOf(name.trim())) }
    fun deleteCategory(name: String) { if(name=="Genel") return; writableDatabase.beginTransaction(); try { writableDatabase.execSQL("UPDATE products SET category='Genel' WHERE category=?",arrayOf(name)); writableDatabase.delete("categories","name=?",arrayOf(name)); writableDatabase.setTransactionSuccessful() } finally { writableDatabase.endTransaction() } }
    fun save(id: Long?, name: String, q: Int, b: Double, s: Double, photo: String?, category: String) { val v=ContentValues().apply { put("name",name);put("quantity",q);put("buy",b);put("sell",s);put("category",category); if(photo==null) putNull("photo") else put("photo",photo) }; if(id==null) writableDatabase.insert("products",null,v) else writableDatabase.update("products",v,"id=?", arrayOf(id.toString())) }
    fun delete(id: Long) { writableDatabase.delete("products","id=?",arrayOf(id.toString())) }
    fun sale(id: Long) { writableDatabase.execSQL("UPDATE products SET quantity=MAX(0,quantity-1) WHERE id=?", arrayOf(id)) }
    fun replace(list: List<StockItem>) { writableDatabase.beginTransaction(); try { writableDatabase.delete("products",null,null); list.forEach { addCategory(it.category); save(null,it.name,it.quantity,it.buy,it.sell,it.photo,it.category) }; writableDatabase.setTransactionSuccessful() } finally { writableDatabase.endTransaction() } }
}'''+s[end:]
s=s.replace('var chosenPhoto by remember { mutableStateOf<String?>(null) }; var editId by remember { mutableStateOf<Long?>(null) }', 'var chosenPhoto by remember { mutableStateOf<String?>(null) }; var editId by remember { mutableStateOf<Long?>(null) }; var category by remember { mutableStateOf("Genel") }; var newCategory by remember { mutableStateOf("") }; var selectedCategory by remember { mutableStateOf("Tümü") }; var categories by remember { mutableStateOf(db.categories()) }')
s=s.replace('put("photo",p.photo)); if(p.photo!=null)', 'put("photo",p.photo).put("category",p.category)); if(p.photo!=null)')
s=s.replace('if(o.isNull("photo")) null else o.getString("photo"))', 'if(o.isNull("photo")) null else o.getString("photo"),if(o.has("category")) o.optString("category","Genel") else "Genel")')
s=s.replace('refresh(); status="Yedek geri yüklendi:', 'refresh(); categories=db.categories(); status="Yedek geri yüklendi:')
s=s.replace('item { Text(if(editId==null) "Yeni ürün ekle" else "Ürünü düzenle",style=MaterialTheme.typography.titleLarge) }', '''item { Text("Bölümler",style=MaterialTheme.typography.titleLarge) }
        item { Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) { OutlinedTextField(newCategory,{newCategory=it},label={Text("Yeni bölüm adı")},modifier=Modifier.weight(1f),singleLine=true); Button(onClick={ if(newCategory.isBlank()) status="Bölüm adı yazın." else { db.addCategory(newCategory.trim()); categories=db.categories(); category=newCategory.trim(); newCategory=""; status="Bölüm eklendi." } }) { Text("Ekle") } } }
        item { LazyRow(horizontalArrangement=Arrangement.spacedBy(8.dp)) { item { FilterChip(selected=selectedCategory=="Tümü",onClick={selectedCategory="Tümü"},label={Text("Tümü")}) }; items(categories) { c -> FilterChip(selected=selectedCategory==c,onClick={selectedCategory=c},label={Text(c)}) } } }
        item { Text(if(editId==null) "Yeni ürün ekle" else "Ürünü düzenle",style=MaterialTheme.typography.titleLarge) }''')
s=s.replace('item { OutlinedTextField(name,{name=it},label={Text("Ürün adı")},modifier=Modifier.fillMaxWidth()) }', 'item { OutlinedTextField(name,{name=it},label={Text("Ürün adı")},modifier=Modifier.fillMaxWidth()) }\n        item { OutlinedTextField(category,{category=it},label={Text("Bölüm / kategori")},modifier=Modifier.fillMaxWidth(),singleLine=true) }')
s=s.replace('db.save(editId,name.trim(),q,b,s,chosenPhoto); refresh(); name="";qty="1";buy="";sell="";chosenPhoto=null;editId=null;status="Ürün telefona kaydedildi."', 'db.addCategory(category.ifBlank { "Genel" }); db.save(editId,name.trim(),q,b,s,chosenPhoto,category.ifBlank { "Genel" }); refresh(); categories=db.categories(); name="";qty="1";buy="";sell="";chosenPhoto=null;editId=null;category="Genel";status="Ürün telefona kaydedildi."')
s=s.replace('items(rows,key={it.id}) { p ->', 'items(rows.filter { selectedCategory=="Tümü" || it.category==selectedCategory },key={it.id}) { p ->')
s=s.replace('Text(p.name,style=MaterialTheme.typography.titleMedium); Text("Adet:', 'Text(p.name,style=MaterialTheme.typography.titleMedium); Text("Bölüm: ${p.category}",style=MaterialTheme.typography.labelMedium); Text("Adet:')
s=s.replace('sell=p.sell.toString();chosenPhoto=p.photo})', 'sell=p.sell.toString();chosenPhoto=p.photo;category=p.category})')
if 'val category: String = "Genel"' not in s or 'LazyRow' not in s or 'category TEXT NOT NULL' not in s:
    raise SystemExit("Category patch did not apply correctly")
p.write_text(s)
