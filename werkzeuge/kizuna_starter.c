/* KIZUNA Windows Starter – laedt keine Dateien aus dem Internet.
   Startet das bestehende Python-Spiel im Ordner der EXE, ohne Konsolenfenster. */
#ifndef UNICODE
#define UNICODE
#endif
#ifndef _UNICODE
#define _UNICODE
#endif
#define WIN32_LEAN_AND_MEAN
#include <windows.h>
#include <wchar.h>

#define PFAD_MAX 32768
static wchar_t basis[PFAD_MAX], programm[PFAD_MAX], befehl[PFAD_MAX*2];
static wchar_t hauptdatei[PFAD_MAX];

static int datei_existiert(const wchar_t* pfad) {
    DWORD attr = GetFileAttributesW(pfad);
    return attr != INVALID_FILE_ATTRIBUTES && !(attr & FILE_ATTRIBUTE_DIRECTORY);
}
static int zusammensetzen(wchar_t* ziel, size_t kapazitaet, const wchar_t* links, const wchar_t* rechts) {
    int anzahl = _snwprintf(ziel, kapazitaet, L"%ls\\%ls", links, rechts);
    return anzahl >= 0 && (size_t)anzahl < kapazitaet;
}
static void meldung(const wchar_t* text) {
    MessageBoxW(NULL, text, L"KIZUNA: Astral Bloom", MB_OK | MB_ICONERROR);
}
/* Return 1 only when the process started successfully and its exit code is zero.
   The probe has a timeout; the game itself may run as long as it likes. */
static int prozess(const wchar_t* exe, const wchar_t* option, int probe) {
    STARTUPINFOW start = {0};
    PROCESS_INFORMATION info = {0};
    DWORD ausgabe = 1;
    start.cb = sizeof(start);
    // CREATE_NO_WINDOW unterdrueckt nur die Konsole; das Pygame-Fenster bleibt sichtbar.
    // The full interpreter path is also passed as executable, not resolved via a shell.
    int n = _snwprintf(befehl, sizeof(befehl)/sizeof(befehl[0]),
        probe ? L"\"%ls\" %ls -c \"import pygame; import spiel.anwendung\"" : L"\"%ls\" %ls \"%ls\"",
        exe, option, hauptdatei);
    if (n < 0 || (size_t)n >= sizeof(befehl)/sizeof(befehl[0])) return 0;
    if (!CreateProcessW(exe,befehl,NULL,NULL,FALSE,CREATE_NO_WINDOW,NULL,basis,&start,&info))
        return 0;
    CloseHandle(info.hThread);
    DWORD result = WaitForSingleObject(info.hProcess,probe ? 12000 : INFINITE);
    if (result == WAIT_OBJECT_0) {
        GetExitCodeProcess(info.hProcess,&ausgabe);
    } else if (probe) {
        TerminateProcess(info.hProcess,1);
        WaitForSingleObject(info.hProcess,2000);
    }
    CloseHandle(info.hProcess);
    return result == WAIT_OBJECT_0 && ausgabe == 0;
}

static int versuche(const wchar_t* exe,const wchar_t* option) {
    if (!datei_existiert(exe) || !prozess(exe,option,1)) return 0;
    if (!prozess(exe,option,0)) {
        meldung(L"Das Spiel wurde mit einem Fehler beendet.\n\n"
                L"Pruefe das Spielprotokoll unter:\n"
                L"%LOCALAPPDATA%\\KizunaAstralBloom\\logs\\spiel.log");
    }
    return 1; // Already tried a valid interpreter; never start the game twice.
}
static int system_suche(const wchar_t* name,const wchar_t* option) {
    DWORD len=SearchPathW(NULL,name,NULL,PFAD_MAX,programm,NULL);
    return len>0 && len<PFAD_MAX && versuche(programm,option);
}

int WINAPI wWinMain(HINSTANCE hInstance,HINSTANCE hPrevInstance,PWSTR cmd,int show) {
    (void)hInstance;(void)hPrevInstance;(void)cmd;(void)show;
    DWORD len=GetModuleFileNameW(NULL,basis,PFAD_MAX);
    if (!len || len>=PFAD_MAX) { meldung(L"Der Spielordner konnte nicht ermittelt werden."); return 1; }
    wchar_t* trennung=wcsrchr(basis,L'\\');
    if (!trennung) { meldung(L"Der Spielordner konnte nicht ermittelt werden."); return 1; }
    *trennung=0;
    if (!zusammensetzen(hauptdatei,PFAD_MAX,basis,L"main.py") || !datei_existiert(hauptdatei)) {
        meldung(L"main.py fehlt.\n\nLege Kizuna-Start.exe direkt neben main.py in den bestehenden Spielordner.\n"
                L"Bei der portablen Version muss zuerst das gesamte ZIP entpackt werden.");
        return 1;
    }
    const wchar_t* lokal[] = {L"runtime\\python.exe",L".venv\\Scripts\\python.exe",
                              L"venv\\Scripts\\python.exe",L"env\\Scripts\\python.exe"};
    for (size_t i=0;i<sizeof(lokal)/sizeof(lokal[0]);i++) {
        if(zusammensetzen(programm,PFAD_MAX,basis,lokal[i]) && versuche(programm,L"")) return 0;
    }
    // Standard-Python-Launcher und Python im PATH als Ersatz für das bestehende Projekt.
    if (system_suche(L"py.exe",L"-3.12")) return 0;
    if (system_suche(L"py.exe",L"-3")) return 0;
    if (system_suche(L"python.exe",L"")) return 0;
    meldung(L"Keine passende Python-Umgebung mit Pygame gefunden.\n\n"
            L"Nutze die vollstaendige portable KIZUNA-Version oder installiere im bestehenden Projekt pygame.");
    return 1;
}
