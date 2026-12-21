from pathlib import Path
p = Path("project/UmitStokKar/app/src/main/java/com/umit/stokkar/MainActivity.kt")
s = p.read_text()
ledger = r"""
data class LedgerEntry(val id: Long, val party: String, val kind: String, val note: String, val amount: Double, val payment: Boolean)
class LedgerDb(ctx: Context) : SQLiteOpenHelper(ctx, "umit_stock.db", null, 3) {
 override fun onCreate(db: SQLiteDatabase) { db.execSQL("CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, party TEXT NOT NULL, kind TEXT NOT NULL, note TEXT NOT NULL, amount REAL NOT NULL, payment INTEGER NOT NULL DEFAULT 0, created_at INTEGER NOT NULL)") }
 override fun onUpgrade(db: SQLiteDatabase, oldVersion: Int, newVersion: Int) { if(oldVersion<3) db.execSQL("CREATE TABLE IF NOT EXISTS ledger(id INTEGER PRIMARY KEY AUTOINCREMENT, party TEXT NOT NULL, kind TEXT NOT NULL, note TEXT NOT NULL, amount REAL NOT NULL, payment INTEGER NOT NULL DEFAULT 0, created_at INTEGER NOT NULL)") }
 fun all(): List<LedgerEntry> { val out=mutableListOf<LedgerEntry>(); readableDatabase.rawQuery("SELECT id,party,kind,note,amount,payment FROM ledger ORDER BY id DESC",null).use { c -> while(c.moveToNext()) out+=LedgerEntry(c.getLong(0),c.getString(1),c.getString(2),c.getString(3),c.getDouble(4),c.getInt(5)==1) }; return out }
 fun add(party:String,kind:String,note:String,amount:Double,payment:Boolean) { val v=ContentValues().apply { put("party",party);put("kind",kind);put("note",note);put("amount",amount);put("payment",if(payment) 1 else 0);put("created_at",System.currentTimeMillis()) }; writableDatabase.insert("ledger",null,v) }
}
"""
if "data class LedgerEntry" not in s: s=s.replace("class MainActivity :",ledger+"\nclass MainActivity :",1)
needle='var chosenPhoto by remember'
insert='''
    val ledgerDb=remember { LedgerDb(ctx) }
    var ledgerRows by remember { mutableStateOf(ledgerDb.all()) }
    var partyName by remember { mutableStateOf("") }
    var ledgerAmount by remember { mutableStateOf("") }
    var ledgerNote by remember { mutableStateOf("") }
    var ledgerKind by remember { mutableStateOf("Müşteri") }
    var ledgerPayment by remember { mutableStateOf(false) }
    fun refreshLedger(){ ledgerRows=ledgerDb.all() }
'''
if "val ledgerDb=remember" not in s: s=s.replace(needle,insert+needle,1)
needle2='        items(rows.filter { selectedCategory=="Tümü" || it.category==selectedCategory },key={it.id}) { p ->'
ui=r'''
        item { Divider(); Text("Cari hesaplar",style=MaterialTheme.typography.titleLarge) }
        item { Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) { FilterChip(selected=ledgerKind=="Müşteri",onClick={ledgerKind="Müşteri"},label={Text("Müşteriler")}); FilterChip(selected=ledgerKind=="Tedarikçi",onClick={ledgerKind="Tedarikçi"},label={Text("Tedarikçiler")}) } }
        item { Row(horizontalArrangement=Arrangement.spacedBy(8.dp)) { FilterChip(selected=!ledgerPayment,onClick={ledgerPayment=false},label={Text(if(ledgerKind=="Müşteri") "Alacak ekle" else "Borç ekle")}); FilterChip(selected=ledgerPayment,onClick={ledgerPayment=true},label={Text("Ödeme kaydet")}) } }
        item { OutlinedTextField(partyName,{partyName=it},label={Text(if(ledgerKind=="Müşteri") "Müşteri adı" else "Tedarikçi adı")},modifier=Modifier.fillMaxWidth(),singleLine=true) }
        item { OutlinedTextField(ledgerAmount,{ledgerAmount=it},label={Text("Tutar (₺)")},modifier=Modifier.fillMaxWidth(),singleLine=true) }
        item { OutlinedTextField(ledgerNote,{ledgerNote=it},label={Text("Açıklama (isteğe bağlı)")},modifier=Modifier.fillMaxWidth(),singleLine=true) }
        item { Button(onClick={ val value=ledgerAmount.replace(',','.').toDoubleOrNull(); if(partyName.isBlank()||value==null||value<=0) status="İsim ve geçerli tutar girin." else { ledgerDb.add(partyName.trim(),ledgerKind,ledgerNote.trim(),value,ledgerPayment);refreshLedger();partyName="";ledgerAmount="";ledgerNote="";status=if(ledgerPayment) "Ödeme kaydedildi." else "Borç/alacak kaydedildi." } },modifier=Modifier.fillMaxWidth()) { Text(if(ledgerPayment) "Ödemeyi kaydet" else "Borç / alacak ekle") } }
        item { Text("Müşteri bakiyeleri",style=MaterialTheme.typography.titleMedium) }
        item { val customers=ledgerRows.filter{it.kind=="Müşteri"}.groupBy{it.party}; Column(verticalArrangement=Arrangement.spacedBy(6.dp)) { if(customers.isEmpty()) Text("Henüz müşteri kaydı yok."); customers.forEach { (party,entries) -> val balance=entries.sumOf{if(it.payment) -it.amount else it.amount}; ElevatedCard { Column(Modifier.fillMaxWidth().padding(10.dp)) { Text(party,style=MaterialTheme.typography.titleMedium); Text("Müşteriden alacağın: ₺%.2f".format(balance)); entries.forEach { e -> Text("\${if(e.payment) "Tahsilat" else "Alacak"} · \${e.note.ifBlank { "İşlem" }} · ₺%.2f".format(e.amount),style=MaterialTheme.typography.bodySmall) } } } } } }
        item { Text("Tedarikçi bakiyeleri",style=MaterialTheme.typography.titleMedium) }
        item { val suppliers=ledgerRows.filter{it.kind=="Tedarikçi"}.groupBy{it.party}; Column(verticalArrangement=Arrangement.spacedBy(6.dp)) { if(suppliers.isEmpty()) Text("Henüz tedarikçi kaydı yok."); suppliers.forEach { (party,entries) -> val balance=entries.sumOf{if(it.payment) -it.amount else it.amount}; ElevatedCard { Column(Modifier.fillMaxWidth().padding(10.dp)) { Text(party,style=MaterialTheme.typography.titleMedium); Text("Tedarikçiye borcun: ₺%.2f".format(balance)); entries.forEach { e -> Text("\${if(e.payment) "Ödeme" else "Borç"} · \${e.note.ifBlank { "İşlem" }} · ₺%.2f".format(e.amount),style=MaterialTheme.typography.bodySmall) } } } } } }
'''
if 'item { Text("Cari hesaplar"' not in s: s=s.replace(needle2,ui+"\n"+needle2,1)
if "data class LedgerEntry" not in s or 'item { Text("Cari hesaplar"' not in s: raise SystemExit("Cari hesap patch failed")
p.write_text(s)
