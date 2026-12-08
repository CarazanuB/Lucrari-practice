from arsenal.windows.inventar import Proces, Eveniment, Inventar


def test_proces_din_temp_e_suspect():
    p = Proces(1, "x.exe", "ana", "C:\\Users\\ana\\AppData\\Local\\Temp\\x.exe")
    assert p.e_suspect() is True


def test_proces_din_windows_nu_e_suspect():
    p = Proces(2, "svchost.exe", "SYSTEM", "C:\\Windows\\System32\\svchost.exe")
    assert p.e_suspect() is False


def test_eveniment_suspect_dupa_id_sau_nivel():
    e_id = Eveniment(4625, "info", "Security", "admin", "Failed logon")
    e_crit = Eveniment(1000, "critical", "App", "SYSTEM", "Crash")
    e_ok = Eveniment(1000, "info", "App", "SYSTEM", "Normal")
    assert e_id.e_suspect() is True
    assert e_crit.e_suspect() is True
    assert e_ok.e_suspect() is False


def test_inventar_suspecte_si_pe_user():
    p1 = Proces(10, "a.exe", "ana", r"C:\Users\ana\AppData\Roaming\a.exe")
    p2 = Proces(20, "b.exe", "ana", r"C:\Windows\System32\b.exe")
    inv = Inventar([p1, p2])
    assert inv.suspecte() == [p1]
    assert inv.pe_user() == {"ana": ["a.exe", "b.exe"]}