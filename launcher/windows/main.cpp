#define UNICODE
#define _UNICODE
#define WIN32_LEAN_AND_MEAN
#define _WIN32_WINNT 0x0601
#include <windows.h>
#include <commdlg.h>
#include <shellapi.h>
#include <string>
#include <vector>
#include <algorithm>

static const int NEW_DOC=101, NEW_SHEET=102, OPEN_FILE=103;
static std::wstring root;
static HFONT font=nullptr;

static void error(HWND owner,const wchar_t* message) {
    MessageBoxW(owner,message,L"Local-WPS",MB_OK|MB_ICONERROR);
}
static std::wstring quote(const std::wstring& s) {
    // Standard Windows command-line argument quoting, including trailing backslashes.
    std::wstring out=L"\""; size_t n=0;
    for(wchar_t c:s) {
        if(c==L'\\') { ++n; continue; }
        if(c==L'"') { out.append(n*2+1,L'\\'); out+=c; }
        else { out.append(n,L'\\'); out+=c; }
        n=0;
    }
    out.append(n*2,L'\\'); return out+L"\"";
}
static bool launch(HWND owner,const std::wstring& arg) {
    const auto dir=root+L"\\engine";
    const auto exe=dir+L"\\DesktopEditors.exe";
    if(GetFileAttributesW(exe.c_str())==INVALID_FILE_ATTRIBUTES) {
        error(owner,L"未找到内核。请将官方 ZIP 解压到本程序旁的 engine 文件夹。");
        return false;
    }
    const auto command=quote(exe)+L" "+quote(arg);
    std::vector<wchar_t> buf(command.begin(),command.end()); buf.push_back(0);
    STARTUPINFOW si{}; si.cb=sizeof(si); PROCESS_INFORMATION pi{};
    if(!CreateProcessW(exe.c_str(),buf.data(),nullptr,nullptr,FALSE,0,nullptr,dir.c_str(),&si,&pi)) {
        std::wstring msg=L"无法启动内核。Windows 错误码："+std::to_wstring(GetLastError());
        error(owner,msg.c_str()); return false;
    }
    CloseHandle(pi.hThread); CloseHandle(pi.hProcess); return true;
}
static bool allowed(const std::wstring& filename) {
    auto dot=filename.find_last_of(L'.');
    if(dot==std::wstring::npos) return false;
    std::wstring ext=filename.substr(dot);
    for(auto& ch:ext) if(ch>=L'A' && ch<=L'Z') ch+=L'a'-L'A';
    const wchar_t* formats[]={L".docx",L".doc",L".wps",L".rtf",L".txt",L".odt",L".xlsx",L".xls",L".et",L".csv",L".ods"};
    for(auto f:formats) if(ext==f) return true;
    return false;
}
static void pick(HWND owner) {
    std::vector<wchar_t> path(32768,0);
    OPENFILENAMEW ofn{}; ofn.lStructSize=sizeof(ofn); ofn.hwndOwner=owner;
    ofn.lpstrFilter=L"文档和表格\0*.docx;*.doc;*.wps;*.rtf;*.txt;*.odt;*.xlsx;*.xls;*.et;*.csv;*.ods\0\0";
    ofn.lpstrFile=path.data(); ofn.nMaxFile=static_cast<DWORD>(path.size());
    ofn.Flags=OFN_FILEMUSTEXIST|OFN_PATHMUSTEXIST|OFN_NOCHANGEDIR|OFN_EXPLORER;
    if(GetOpenFileNameW(&ofn)) {
        if(!allowed(path.data())) {error(owner,L"请选择文档或表格。");return;}
        launch(owner,L"--edit="+std::wstring(path.data()));
    } else if(CommDlgExtendedError()) error(owner,L"无法打开文件选择器。");
}
static void control(HWND hwnd,const wchar_t* klass,const wchar_t* text,int id,int x,int y,int w,int h,DWORD style) {
    HWND c=CreateWindowExW(0,klass,text,WS_CHILD|WS_VISIBLE|style,x,y,w,h,hwnd,reinterpret_cast<HMENU>(static_cast<INT_PTR>(id)),GetModuleHandleW(nullptr),nullptr);
    SendMessageW(c,WM_SETFONT,reinterpret_cast<WPARAM>(font),TRUE);
}
static LRESULT CALLBACK window(HWND hwnd,UINT msg,WPARAM wp,LPARAM lp) {
    switch(msg) {
        case WM_CREATE:
            font=static_cast<HFONT>(GetStockObject(DEFAULT_GUI_FONT));
            control(hwnd,L"STATIC",L"Local-WPS · 本地办公",0,24,22,320,24,0);
            control(hwnd,L"STATIC",L"文件保存在本地。格式兼容性仍在测试。",0,24,58,340,24,0);
            control(hwnd,L"BUTTON",L"新建文档",NEW_DOC,24,96,156,48,BS_PUSHBUTTON|WS_TABSTOP);
            control(hwnd,L"BUTTON",L"新建表格",NEW_SHEET,194,96,156,48,BS_PUSHBUTTON|WS_TABSTOP);
            control(hwnd,L"BUTTON",L"打开本地文件",OPEN_FILE,24,158,326,44,BS_PUSHBUTTON|WS_TABSTOP);
            return 0;
        case WM_COMMAND:
            switch(LOWORD(wp)) {
                case NEW_DOC: launch(hwnd,L"--new:word"); return 0;
                case NEW_SHEET: launch(hwnd,L"--new:cell"); return 0;
                case OPEN_FILE: pick(hwnd); return 0;
            }
            break;
        case WM_DESTROY: PostQuitMessage(0); return 0;
    }
    return DefWindowProcW(hwnd,msg,wp,lp);
}
int WINAPI wWinMain(HINSTANCE h,HINSTANCE,PWSTR,int show) {
    std::vector<wchar_t> path(32768,0);
    DWORD n=GetModuleFileNameW(nullptr,path.data(),static_cast<DWORD>(path.size()));
    if(!n || n>=path.size()) return 1;
    root=std::wstring(path.data(),n); root.resize(root.find_last_of(L'\\'));
    int argc=0;
    LPWSTR* argv=CommandLineToArgvW(GetCommandLineW(),&argc);
    if(argv && argc>1) {
        std::wstring arg=argv[1];
        bool valid=false;
        if(argc==2 && (arg==L"--new:word" || arg==L"--new:cell")) valid=true;
        else if(argc==3 && arg==L"--open") {
            std::vector<wchar_t> full(32768,0);
            DWORD len=GetFullPathNameW(argv[2],static_cast<DWORD>(full.size()),full.data(),nullptr);
            if(len && len<full.size() && allowed(full.data())) {
                DWORD attrs=GetFileAttributesW(full.data());
                if(attrs!=INVALID_FILE_ATTRIBUTES && !(attrs&FILE_ATTRIBUTE_DIRECTORY)) {
                    arg=L"--edit="+std::wstring(full.data()); valid=true;
                }
            }
        }
        LocalFree(argv);
        if(!valid) return 2;
        return launch(nullptr,arg)?0:1;
    }
    if(argv) LocalFree(argv);
    WNDCLASSW wc{}; wc.hInstance=h; wc.lpfnWndProc=window; wc.lpszClassName=L"LocalWPSLauncher";
    wc.hCursor=LoadCursorW(nullptr,IDC_ARROW); wc.hbrBackground=reinterpret_cast<HBRUSH>(COLOR_WINDOW+1);
    if(!RegisterClassW(&wc)) return 1;
    HWND hwnd=CreateWindowExW(0,wc.lpszClassName,L"Local-WPS",WS_OVERLAPPED|WS_CAPTION|WS_SYSMENU|WS_MINIMIZEBOX,CW_USEDEFAULT,CW_USEDEFAULT,390,260,nullptr,nullptr,h,nullptr);
    if(!hwnd) return 1;
    ShowWindow(hwnd,show); UpdateWindow(hwnd);
    MSG msg{}; while(GetMessageW(&msg,nullptr,0,0)>0) {if(!IsDialogMessageW(hwnd,&msg)){TranslateMessage(&msg);DispatchMessageW(&msg);}}
    return static_cast<int>(msg.wParam);
}
