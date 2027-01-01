def apply(mod):
    from kivy.app import App
    from kivy.clock import Clock
    from kivy.core.clipboard import Clipboard
    from kivy.uix.boxlayout import BoxLayout
    from kivy.uix.button import Button
    from kivy.uix.label import Label
    from kivy.uix.textinput import TextInput
    from kivy.uix.scrollview import ScrollView
    import routing, board, i18n
    engine = mod.engine
    outbox = mod.outbox
    contacts = mod.contacts
    config = mod.config
    MDBubble = mod.MDBubble
    Pill = mod.Pill
    Avatar = mod.Avatar
    now_str = mod.now_str
    try: i18n.set_lang(str(config.get("language", "en") or "en"))
    except Exception: pass
    def A(): return App.get_running_app()
    def btn(text, cb, primary=False, h=44):
        a = A()
        b = Button(text=text, size_hint_y=None, height=h, background_normal="", background_color=a.theme_primary if primary else a.theme_surface, color=[1,1,1,1] if primary else a.theme_text, bold=True, font_size="12sp")
        b.bind(on_press=cb)
        return b
    def lbl(text, size="12sp", muted=False, h=None, bold=False):
        a = A()
        L = Label(text=text, font_size=size, halign="center", color=a.theme_muted if muted else a.theme_text, bold=bold)
        if h:
            L.size_hint_y = None
            L.height = h
        return L
    def ti(hint, val=""):
        a = A()
        return TextInput(hint_text=hint, text=val, multiline=False, size_hint_y=None, height=44, background_color=a.theme_surface, foreground_color=a.theme_text)
    def chat_load(self, name, hash_code):
        self.current_name = name
        self.current_hash = hash_code
        a = A()
        self.header.clear_widgets()
        back = Button(text="<", size_hint_x=0.14, background_normal="", background_color=a.theme_surface, color=a.theme_text, bold=True)
        back.bind(on_press=lambda x: setattr(self.manager, "current", "chats"))
        self.header.add_widget(back)
        self.header.add_widget(Label(text=name + "\n" + routing.short(hash_code), color=a.theme_text, font_size="13sp", bold=True))
        dest = routing.resolve(engine, hash_code)
        self.header.add_widget(Pill(text="NEAR" if dest else "QUEUED", bg_color=[0.24,0.86,0.52,1] if dest else [1,0.690,0.125,1]))
        self.refresh_msgs()
    def chat_refresh(self, *a):
        h = getattr(self, "current_hash", "")
        if not h: return
        app = A()
        try: rows = outbox.get_history(h)
        except Exception as e:
            print("CHAT: history error", e)
            return
        if len(rows) == len(self.msg_list.children): return
        self.msg_list.clear_widgets()
        for mid, text, status, created, direction in rows:
            me = (direction == "out")
            b = MDBubble(is_me=me)
            b.add_widget(Label(text=text, color=[1,1,1,1] if me else app.theme_text, font_size="12sp", size_hint_y=None, height=32))
            meta = (str(status) + " " + now_str(created)) if me else now_str(created)
            b.add_widget(Label(text=meta, color=[1,1,1,0.8] if me else app.theme_muted, font_size="9sp", size_hint_y=None, height=14))
            self.msg_list.add_widget(b)
    def chat_send(self, instance):
        text = self.txt_input.text.strip()
        h = getattr(self, "current_hash", "")
        if not text or not h: return
        dest = routing.resolve(engine, h)
        if dest:
            try: engine.send_message(dest, text)
            except Exception as e:
                print("CHAT: send error", e)
                outbox.queue_message(h, text)
        else:
            outbox.queue_message(h, text)
            print("CHAT: queued - peer not announced yet")
        self.txt_input.text = ""
        self.refresh_msgs()
    def chat_enter(self, *a):
        self._wire_ev = Clock.schedule_interval(self.refresh_msgs, 2.0)
    def chat_leave(self, *a):
        ev = getattr(self, "_wire_ev", None)
        if ev:
            ev.cancel()
            self._wire_ev = None
    C = mod.ChatDetailScreen
    C.load_contact = chat_load
    C.refresh_msgs = chat_refresh
    C.send_msg = chat_send
    C.on_pre_enter = chat_enter
    C.on_leave = chat_leave
    def prof(self, *a):
        app = A()
        self.layout.clear_widgets()
        code = str(getattr(engine, "my_code", "") or "")
        name = str(config.get("display_name", "Me") or "Me")
        self.layout.add_widget(Avatar(initial=name[0].upper(), bg_color=app.theme_primary, size=[80,80]))
        self.layout.add_widget(lbl(name, "20sp", h=32, bold=True))
        self.layout.add_widget(lbl("MY CODE - share all 32 characters", "9sp", muted=True, h=16))
        self.layout.add_widget(lbl(code, "10sp", h=40))
        try:
            st = BoxLayout(spacing=10, size_hint_y=None, height=46)
            st.add_widget(lbl(str(len(outbox.get_threads())) + "\nChats", "12sp", h=44, bold=True))
            st.add_widget(lbl(str(len(contacts.get_contacts())) + "\nContacts", "12sp", h=44, bold=True))
            self.layout.add_widget(st)
        except Exception: pass
        ni = ti("Your name", name)
        self.layout.add_widget(ni)
        def save(x):
            config.set("display_name", ni.text.strip() or "Me")
            prof(self)
        self.layout.add_widget(btn("Save name", save))
        self.layout.add_widget(btn(i18n.t("copy"), lambda x: Clipboard.copy(code), primary=True))
        self.layout.add_widget(btn(i18n.t("pair"), lambda x: setattr(self.manager, "current", "pair")))
        self.layout.add_widget(lbl("No password reset. Back up the identity file.", "9sp", muted=True, h=28))
    mod.ProfileScreen.refresh = prof
    mod.ProfileScreen.on_pre_enter = prof
    def boardview(self, *a):
        app = A()
        self.clear_widgets()
        root = BoxLayout(orientation="vertical", padding=15, spacing=8)
        top = BoxLayout(size_hint_y=None, height=44, spacing=8)
        top.add_widget(lbl(i18n.t("board"), "16sp", bold=True))
        top.add_widget(Pill(text="24h", bg_color=[1,0.690,0.125,1]))
        root.add_widget(top)
        inp = ti("Post to the board")
        root.add_widget(inp)
        def do_post(x):
            t = inp.text.strip()
            if not t: return
            board.post(str(config.get("display_name", "Me") or "Me"), t)
            inp.text = ""
            boardview(self)
        root.add_widget(btn("Post", do_post, primary=True))
        sc = ScrollView()
        col = BoxLayout(orientation="vertical", spacing=6, size_hint_y=None)
        col.bind(minimum_height=col.setter("height"))
        try:
            board.purge(24)
            rows = board.recent(50)
        except Exception: rows = []
        if not rows: col.add_widget(lbl(i18n.t("no_posts"), "12sp", muted=True, h=60))
        for author, text, ts in rows:
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=62, padding=6)
            card.add_widget(lbl(str(author) + "  " + now_str(ts), "10sp", muted=True, h=18))
            card.add_widget(lbl(str(text), "12sp", h=38))
            col.add_widget(card)
        sc.add_widget(col)
        root.add_widget(sc)
        self.add_widget(root)
    mod.StatusScreen.on_pre_enter = boardview
    def setview(self, *a):
        app = A()
        self.clear_widgets()
        root = BoxLayout(orientation="vertical", padding=18, spacing=8)
        root.add_widget(lbl(i18n.t("settings"), "18sp", bold=True, h=30))
        row = BoxLayout(size_hint_y=None, height=44, spacing=6)
        def mk(lang):
            def cb(x):
                config.set("language", lang)
                i18n.set_lang(lang)
                print("SETTINGS: language", lang)
                setview(self)
            return cb
        for lc, nm in [("en","EN"),("lg","LG"),("sw","SW")]:
            row.add_widget(btn(nm, mk(lc), primary=(i18n.get_lang()==lc)))
        root.add_widget(row)
        root.add_widget(btn("Toggle theme", lambda x: app.toggle_theme()))
        ro = bool(config.get("radio_only", False))
        def tog(x):
            config.set("radio_only", not ro)
            setview(self)
        root.add_widget(btn("Radio only: " + ("ON" if ro else "OFF"), tog))
        di = ti("Drum address host:port", str(config.get("drum_address", "") or ""))
        root.add_widget(di)
        root.add_widget(btn("Save drum address", lambda x: config.set("drum_address", di.text.strip())))
        root.add_widget(lbl("ZICA 0.1 - GPLv3 - RSSA Ltd", "10sp", muted=True, h=24))
        self.add_widget(root)
    mod.SettingsScreen.on_pre_enter = setview
    def pairview(self, *a):
        app = A()
        self.clear_widgets()
        root = BoxLayout(orientation="vertical", padding=18, spacing=6)
        root.add_widget(lbl(i18n.t("pair"), "18sp", bold=True, h=30))
        code = str(getattr(engine, "my_code", "") or "")
        root.add_widget(lbl("MY CODE", "9sp", muted=True, h=14))
        root.add_widget(lbl(code, "10sp", h=36))
        root.add_widget(btn(i18n.t("copy"), lambda x: Clipboard.copy(code), primary=True, h=40))
        root.add_widget(lbl("Paste their full 32-character code", "10sp", muted=True, h=18))
        ci = ti("their full code")
        ni = ti("their name")
        root.add_widget(ci)
        root.add_widget(ni)
        def do_pair(x):
            c = routing.normalize(ci.text)
            if len(c) != 32:
                print("PAIR: need 32 hex chars, got", len(c))
                return
            nm = ni.text.strip() or routing.short(c)
            contacts.add_contact(nm, c)
            print("PAIR: saved", nm, routing.short(c))
            self.manager.current = "nearby"
        root.add_widget(btn("Save contact", do_pair, primary=True, h=40))
        sc = ScrollView()
        col = BoxLayout(orientation="vertical", spacing=4, size_hint_y=None)
        col.bind(minimum_height=col.setter("height"))
        try: rows = contacts.get_contacts()
        except Exception: rows = []
        for r in rows:
            h, nm, blocked = r[0], r[1], r[3]
            line = BoxLayout(size_hint_y=None, height=38, spacing=6)
            line.add_widget(lbl(str(nm) + " " + routing.short(h) + (" BLOCKED" if blocked else ""), "11sp", h=34))
            def mk(hh=h, bb=blocked):
                def cb(x):
                    if bb: contacts.unblock(hh)
                    else: contacts.block(hh)
                    pairview(self)
                return cb
            line.add_widget(btn("Unblock" if blocked else "Block", mk(), h=34))
            col.add_widget(line)
        sc.add_widget(col)
        root.add_widget(sc)
        self.add_widget(root)
    mod.PairScreen.on_pre_enter = pairview
    print("WIRE: applied")
