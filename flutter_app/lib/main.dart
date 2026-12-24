import "package:flutter/material.dart";
import "dart:convert";
import "package:http/http.dart" as http;

const Color cBg = Color(0xFF06090F);
const Color cSurface = Color(0xFF111A2B);
const Color cGold = Color(0xFFFFB020);
const Color cInk = Color(0xFFF4EFE5);
const Color cMuted = Color(0xFF8FA2BE);
const String bridgeUrl = "http://127.0.0.1:8000";

void main() { runApp(const ZicaApp()); }

class ZicaApp extends StatelessWidget {
  const ZicaApp({super.key});
  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: "ZICA",
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        scaffoldBackgroundColor: cBg,
        colorScheme: ColorScheme.fromSeed(seedColor: cGold, brightness: Brightness.dark),
        useMaterial3: true,
        bottomNavigationBarTheme: const BottomNavigationBarThemeData(
          backgroundColor: cSurface,
          selectedItemColor: cGold,
          unselectedItemColor: cMuted,
          type: BottomNavigationBarType.fixed,
        ),
      ),
      home: const HomeScreen(),
    );
  }
}

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});
  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  int _currentIndex = 0;
  String _myCode = "Loading...";
  List<dynamic> _contacts = [];

  @override
  void initState() {
    super.initState();
    _fetchData();
  }

  Future<void> _fetchData() async {
    try {
      final idRes = await http.get(Uri.parse("$bridgeUrl/identity"));
      if (idRes.statusCode == 200) {
        setState(() { _myCode = jsonDecode(idRes.body)["code"]; });
      }
      final conRes = await http.get(Uri.parse("$bridgeUrl/contacts"));
      if (conRes.statusCode == 200) {
        setState(() { _contacts = jsonDecode(conRes.body); });
      }
    } catch (e) { setState(() { _myCode = "Bridge offline"; }); }
  }

  @override
  Widget build(BuildContext context) {
    final screens = [
      NearbyScreen(contacts: _contacts),
      ChatsScreen(contacts: _contacts),
      ProfileScreen(code: _myCode),
      const SettingsScreen(),
    ];
    return Scaffold(
      body: screens[_currentIndex],
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _currentIndex,
        onTap: (index) => setState(() => _currentIndex = index),
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.radar), label: "Nearby"),
          BottomNavigationBarItem(icon: Icon(Icons.chat_bubble), label: "Chats"),
          BottomNavigationBarItem(icon: Icon(Icons.person), label: "Profile"),
          BottomNavigationBarItem(icon: Icon(Icons.settings), label: "Settings"),
        ],
      ),
    );
  }
}

// --- TAB 1: NEARBY ---
class NearbyScreen extends StatelessWidget {
  final List<dynamic> contacts;
  const NearbyScreen({super.key, required this.contacts});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: cBg,
      appBar: AppBar(title: const Text("Abali kumpi", style: TextStyle(color: cGold, fontWeight: FontWeight.bold)), backgroundColor: cBg, elevation: 0),
      body: contacts.isEmpty
        ? const Center(child: Text("No peers found.", style: TextStyle(color: cMuted)))
        : ListView.builder(
            padding: const EdgeInsets.all(16),
            itemCount: contacts.length,
            itemBuilder: (context, index) {
              final c = contacts[index];
              return Card(
                color: cSurface,
                margin: const EdgeInsets.only(bottom: 12),
                child: ListTile(
                  leading: CircleAvatar(backgroundColor: cGold, child: Text(c["name"][0], style: const TextStyle(color: Colors.black, fontWeight: FontWeight.bold))),
                  title: Row(children: [Text(c["name"], style: const TextStyle(color: cInk, fontWeight: FontWeight.bold)), const SizedBox(width: 8), Container(padding: const EdgeInsets.all(4), decoration: BoxDecoration(color: Colors.green.withOpacity(0.2), borderRadius: BorderRadius.circular(4)), child: const Text("PAIRED", style: TextStyle(color: Colors.green, fontSize: 10, fontWeight: FontWeight.bold)))]),
                  subtitle: Text("${c["hash"].substring(0, 8)} · 40m", style: const TextStyle(color: cMuted, fontFamily: "monospace")),
                  trailing: Row(mainAxisSize: MainAxisSize.min, children: [Icon(Icons.signal_cellular_alt, color: Colors.green), const SizedBox(width: 8)]),
                ),
              );
            },
          ),
    );
  }
}

// --- TAB 2: CHATS ---
class ChatsScreen extends StatelessWidget {
  final List<dynamic> contacts;
  const ChatsScreen({super.key, required this.contacts});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: cBg,
      appBar: AppBar(title: const Text("Emboozi", style: TextStyle(color: cGold, fontWeight: FontWeight.bold)), backgroundColor: cBg, elevation: 0),
      body: contacts.isEmpty
        ? const Center(child: Text("No chats yet.", style: TextStyle(color: cMuted)))
        : ListView.builder(
            padding: const EdgeInsets.all(16),
            itemCount: contacts.length,
            itemBuilder: (context, index) {
              final c = contacts[index];
              return Card(
                color: cSurface,
                margin: const EdgeInsets.only(bottom: 12),
                child: ListTile(
                  onTap: () { Navigator.push(context, MaterialPageRoute(builder: (context) => ChatDetailScreen(contact: c))); },
                  leading: CircleAvatar(backgroundColor: cGold, child: Text(c["name"][0], style: const TextStyle(color: Colors.black, fontWeight: FontWeight.bold))),
                  title: Text(c["name"], style: const TextStyle(color: cInk, fontWeight: FontWeight.bold)),
                  subtitle: const Text("Tap to open chat...", style: TextStyle(color: cMuted)),
                  trailing: const Icon(Icons.chevron_right, color: cMuted),
                ),
              );
            },
          ),
    );
  }
}

// --- CHAT DETAIL ---
class ChatDetailScreen extends StatefulWidget {
  final Map<String, dynamic> contact;
  const ChatDetailScreen({super.key, required this.contact});
  @override
  State<ChatDetailScreen> createState() => _ChatDetailScreenState();
}

class _ChatDetailScreenState extends State<ChatDetailScreen> {
  final TextEditingController _controller = TextEditingController();
  final List<Map<String, dynamic>> _messages = [];

  void _sendMessage() async {
    if (_controller.text.isEmpty) return;
    final text = _controller.text;
    setState(() { _messages.add({"text": text, "isMe": true}); _controller.clear(); });
    await http.post(Uri.parse("$bridgeUrl/send"), body: {"to_hash": widget.contact["hash"], "text": text});
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: cBg,
      appBar: AppBar(
        title: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [Text(widget.contact["name"], style: const TextStyle(color: cInk, fontSize: 16)), Text(widget.contact["hash"].substring(0, 8), style: const TextStyle(color: cMuted, fontSize: 12, fontFamily: "monospace"))]),
        backgroundColor: cBg,
        elevation: 0,
      ),
      body: Column(
        children: [
          Expanded(
            child: ListView.builder(
              padding: const EdgeInsets.all(16),
              itemCount: _messages.length,
              itemBuilder: (context, index) {
                final msg = _messages[index];
                final isMe = msg["isMe"] as bool;
                return Container(
                  alignment: isMe ? Alignment.centerRight : Alignment.centerLeft,
                  margin: const EdgeInsets.only(bottom: 12),
                  child: Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(color: isMe ? cGold : cSurface, borderRadius: BorderRadius.circular(12)),
                    child: Text(msg["text"], style: TextStyle(color: isMe ? Colors.black : cInk)),
                  ),
                );
              },
            ),
          ),
          Container(
            padding: const EdgeInsets.all(8),
            color: cSurface,
            child: Row(
              children: [
                Expanded(child: TextField(controller: _controller, style: const TextStyle(color: cInk), decoration: const InputDecoration(hintText: "Write message...", hintStyle: TextStyle(color: cMuted), border: InputBorder.none))),
                IconButton(icon: const Icon(Icons.send, color: cGold), onPressed: _sendMessage),
              ],
            ),
          ),
        ],
      ),
    );
  }
}

// --- TAB 3: PROFILE ---
class ProfileScreen extends StatelessWidget {
  final String code;
  const ProfileScreen({super.key, required this.code});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: cBg,
      appBar: AppBar(title: const Text("Profile", style: TextStyle(color: cGold, fontWeight: FontWeight.bold)), backgroundColor: cBg, elevation: 0),
      body: Padding(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          children: [
            const CircleAvatar(radius: 40, backgroundColor: cGold, child: Text("N", style: TextStyle(fontSize: 30, color: Colors.black, fontWeight: FontWeight.bold))),
            const SizedBox(height: 20),
            const Text("Nakato", style: TextStyle(color: cInk, fontSize: 24, fontWeight: FontWeight.bold)),
            const SizedBox(height: 30),
            Row(children: const [Text("My Code", style: TextStyle(color: cGold, fontSize: 16)), Spacer(), Text("4 Chats", style: TextStyle(color: cMuted, fontSize: 14)), SizedBox(width: 20), Text("1 Drum", style: TextStyle(color: cMuted, fontSize: 14))]),
            const SizedBox(height: 10),
            Container(padding: const EdgeInsets.all(16), color: cSurface, width: double.infinity, child: Text(code, style: const TextStyle(color: cInk, fontFamily: "monospace", fontSize: 14))),
          ],
        ),
      ),
    );
  }
}

// --- TAB 4: SETTINGS ---
class SettingsScreen extends StatelessWidget {
  const SettingsScreen({super.key});
  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: cBg,
      appBar: AppBar(title: const Text("Entegeka", style: TextStyle(color: cGold, fontWeight: FontWeight.bold)), backgroundColor: cBg, elevation: 0),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(color: cSurface, child: SwitchListTile(title: const Text("Radio Only", style: TextStyle(color: cInk)), subtitle: const Text("Never use internet", style: TextStyle(color: cMuted)), value: false, activeColor: cGold, onChanged: (v){})),
          Card(color: cSurface, child: SwitchListTile(title: const Text("Internet Boost", style: TextStyle(color: cInk)), subtitle: const Text("Sync drums wider", style: TextStyle(color: cMuted)), value: true, activeColor: cGold, onChanged: (v){})),
          const SizedBox(height: 20),
          const Center(child: Text("ZICA v0.2.0 · RSSA Ltd", style: TextStyle(color: cMuted, fontSize: 12))),
        ],
      ),
    );
  }
}
