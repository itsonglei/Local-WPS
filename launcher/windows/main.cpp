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
static HFONT titleFont=nullptr, bodyFont=nullptr, cardFont=nullptr;
static int dpi=96;
static int px(int n){return MulDiv(n,dpi,96);}
static COLORREF ink=RGB(29,40,57), muted=RGB(100,116,139), canvas=RGB(245,247,250);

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
    const auto command=quote(exe)+L" --keeplang:zh-CN "+quote(arg);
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
static HFONT makeFont(int size,int weight) {
    return CreateFontW(-px(size),0,0,0,weight,FALSE,FALSE,FALSE,DEFAULT_CHARSET,OUT_DEFAULT_PRECIS,CLIP_DEFAULT_PRECIS,CLEARTYPE_QUALITY,DEFAULT_PITCH,L"Microsoft YaHei");
}
static void label(HDC dc,RECT rect,const wchar_t* text,HFONT f,COLORREF color,UINT flags=DT_LEFT|DT_SINGLELINE|DT_VCENTER) {
    auto old=SelectObject(dc,f);
    SetBkMode(dc,TRANSPARENT); SetTextColor(dc,color);
    DrawTextW(dc,text,-1,&rect,flags|DT_NOPREFIX);
    SelectObject(dc,old);
}
static RECT rect(int x,int y,int w,int h){return RECT{px(x),px(y),px(x+w),px(y+h)};}
static void rounded(HDC dc,RECT r,COLORREF fill,COLORREF stroke,int radius) {
    HBRUSH brush=CreateSolidBrush(fill); HPEN pen=CreatePen(PS_SOLID,1,stroke);
    auto b=SelectObject(dc,brush),p=SelectObject(dc,pen);
    RoundRect(dc,r.left,r.top,r.right,r.bottom,px(radius),px(radius));
    SelectObject(dc,b); SelectObject(dc,p); DeleteObject(brush); DeleteObject(pen);
}
static void button(HWND hwnd,const wchar_t* text,int id,int x,int y,int w,int h) {
    HWND c=CreateWindowExW(0,L"BUTTON",text,WS_CHILD|WS_VISIBLE|BS_OWNERDRAW|WS_TABSTOP,px(x),px(y),px(w),px(h),hwnd,reinterpret_cast<HMENU>(static_cast<INT_PTR>(id)),GetModuleHandleW(nullptr),nullptr);
    SendMessageW(c,WM_SETFONT,reinterpret_cast<WPARAM>(bodyFont),TRUE);
}
static LRESULT CALLBACK window(HWND hwnd,UINT msg,WPARAM wp,LPARAM lp) {
    switch(msg) {
        case WM_CREATE:
            titleFont=makeFont(28,FW_SEMIBOLD); bodyFont=makeFont(14,FW_NORMAL); cardFont=makeFont(20,FW_SEMIBOLD);
            button(hwnd,L"新建文档",NEW_DOC,32,142,244,142);
            button(hwnd,L"新建表格",NEW_SHEET,292,142,244,142);
            button(hwnd,L"打开本地文件",OPEN_FILE,32,302,504,52);
            return 0;
        case WM_ERASEBKGND: {
            RECT r; GetClientRect(hwnd,&r);
            HBRUSH b=CreateSolidBrush(canvas); FillRect(reinterpret_cast<HDC>(wp),&r,b); DeleteObject(b);return 1;
        }
        case WM_PAINT:{
            PAINTSTRUCT ps{}; HDC dc=BeginPaint(hwnd,&ps);
            label(dc,rect(32,22,504,32),L"Local-WPS",cardFont,ink);
            label(dc,rect(32,61,504,38),L"开始本地办公",titleFont,ink);
            label(dc,rect(32,102,504,25),L"创建文档、处理表格，或打开电脑中的文件。",bodyFont,muted);
            label(dc,rect(32,374,504,24),L"本地文件 · 无需登录   |   内核：ONLYOFFICE",bodyFont,muted);
            EndPaint(hwnd,&ps);return 0;
        }
        case WM_DRAWITEM:{
            auto* d=reinterpret_cast<DRAWITEMSTRUCT*>(lp);
            if(!d || d->CtlType!=ODT_BUTTON)break;
            HDC dc=d->hDC; RECT r=d->rcItem; bool active=(d->itemState&ODS_SELECTED)!=0;
            const bool doc=d->CtlID==NEW_DOC, open=d->CtlID==OPEN_FILE;
            const COLORREF accent=doc?RGB(37,99,235):RGB(22,125,86);
            HBRUSH bg=CreateSolidBrush(canvas); FillRect(dc,&r,bg);DeleteObject(bg);
            rounded(dc,r,active?RGB(230,236,245):RGB(255,255,255),RGB(216,224,234),16);
            if(open){
                label(dc,r,L"打开本地文件",cardFont,ink,DT_CENTER|DT_SINGLELINE|DT_VCENTER);
            }else{
                rounded(dc,rect(18,16,68,32),doc?RGB(231,239,255):RGB(222,244,233),doc?RGB(231,239,255):RGB(222,244,233),10);
                label(dc,rect(18,16,68,32),doc?L"DOCX":L"XLSX",bodyFont,accent,DT_CENTER|DT_SINGLELINE|DT_VCENTER);
                label(dc,rect(18,62,210,31),doc?L"新建文档":L"新建表格",cardFont,ink);
                label(dc,rect(18,100,210,24),doc?L"文字、排版与审阅":L"数据、公式与图表",bodyFont,muted);
            }
            if(d->itemState&ODS_FOCUS){RECT focus=r; InflateRect(&focus,-px(5),-px(5));DrawFocusRect(dc,&focus);}
            return TRUE;
        }
        case WM_COMMAND:
            switch(LOWORD(wp)) {
                case NEW_DOC: launch(hwnd,L"--new:word"); return 0;
                case NEW_SHEET: launch(hwnd,L"--new:cell"); return 0;
                case OPEN_FILE: pick(hwnd); return 0;
            }
            break;
        case WM_DESTROY:
            DeleteObject(titleFont);DeleteObject(bodyFont);DeleteObject(cardFont);PostQuitMessage(0);return 0;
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
    SetProcessDPIAware();
    HDC screen=GetDC(nullptr); if(screen){dpi=GetDeviceCaps(screen,LOGPIXELSX);ReleaseDC(nullptr,screen);}
    WNDCLASSW wc{}; wc.hInstance=h; wc.lpfnWndProc=window; wc.lpszClassName=L"LocalWPSLauncher";
    wc.hIcon=LoadIconW(h,MAKEINTRESOURCEW(101)); wc.hCursor=LoadCursorW(nullptr,IDC_ARROW); wc.hbrBackground=reinterpret_cast<HBRUSH>(COLOR_WINDOW+1);
    if(!RegisterClassW(&wc)) return 1;
    DWORD style=WS_OVERLAPPED|WS_CAPTION|WS_SYSMENU|WS_MINIMIZEBOX;
    RECT size={0,0,px(568),px(414)};AdjustWindowRect(&size,style,FALSE);
    HWND hwnd=CreateWindowExW(0,wc.lpszClassName,L"Local-WPS",style,CW_USEDEFAULT,CW_USEDEFAULT,size.right-size.left,size.bottom-size.top,nullptr,nullptr,h,nullptr);
    if(!hwnd) return 1;
    ShowWindow(hwnd,show); UpdateWindow(hwnd);
    MSG msg{}; while(GetMessageW(&msg,nullptr,0,0)>0) {if(!IsDialogMessageW(hwnd,&msg)){TranslateMessage(&msg);DispatchMessageW(&msg);}}
    return static_cast<int>(msg.wParam);
}
