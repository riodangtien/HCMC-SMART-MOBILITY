window.designData = {
  "tokens": {
    "$schemaVersion": "1.1.0",
    "$description": "HCMC Smart Mobility · Bảng 5.1–5.3 và các token triển khai Phase 05A; lớp bề mặt Soft UI từ v1.1.0",
    "color": {
      "brand": {
        "primary": "#0A6CFF",
        "night": "#0B1B3F",
        "white": "#FFFFFF",
        "ai": "#7B3FF2",
        "warning": "#FF7A1A"
      },
      "traffic": {
        "free": {
          "hex": "#1FC7A6",
          "label": "Thông thoáng",
          "dash": "",
          "range": "V/C < 0,70"
        },
        "slow": {
          "hex": "#FFC83D",
          "label": "Chậm",
          "dash": "15 10",
          "range": "0,70 ≤ V/C < 0,95"
        },
        "congested": {
          "hex": "#FF7A1A",
          "label": "Ùn tắc",
          "dash": "5 5",
          "range": "0,95 ≤ V/C < 1,20"
        },
        "stopped": {
          "hex": "#E5383B",
          "label": "Tê liệt",
          "dash": "1 7",
          "range": "V/C ≥ 1,20 hoặc dừng hẳn"
        }
      },
      "secondary": {
        "slate": "#6B8AB8",
        "neutral": "#9AA5B8"
      },
      "semantic": {
        "warning": "#FF7A1A",
        "critical": "#E5383B",
        "suggestion": "#7B3FF2",
        "success": "#1FC7A6",
        "unknown": "#9AA5B8"
      },
      "theme": {
        "light": {
          "canvas": "#E3E8F0",
          "surface": "#EDF1F6",
          "mutedSurface": "#DCE3ED",
          "well": "#DAE1EB",
          "ink": "#0B1B3F",
          "muted": "#43597A",
          "line": "#C3CEDD",
          "controlBorder": "#61799C",
          "focus": "#1B56C1",
          "primaryBg": "#174FB7",
          "primaryShade": "#103E94",
          "onPrimary": "#FFFFFF",
          "aiSurface": "#ECE4FB",
          "aiInk": "#5017A6",
          "warningSurface": "#F6E9D6",
          "warningInk": "#7E370A",
          "errorSurface": "#F6E2E6",
          "errorInk": "#8B1A2C",
          "faceLight": "#F5F8FC",
          "faceShade": "#E2E8F0",
          "recessLight": "#EBF0F6",
          "recessShade": "#D3DBE7",
          "edgeLight": "#FFFFFF",
          "edgeShade": "#B6C3D5",
          "highlight": "#FFFFFFE0",
          "shade": "#2B416B4D"
        },
        "dark": {
          "canvas": "#0A1530",
          "surface": "#14223F",
          "mutedSurface": "#1B2C4D",
          "well": "#0C1832",
          "ink": "#F1F6FF",
          "muted": "#B2C6E5",
          "line": "#2C4570",
          "controlBorder": "#829BC4",
          "focus": "#A9CAFF",
          "primaryBg": "#A9CAFF",
          "primaryShade": "#7EA8EE",
          "onPrimary": "#0B1B3F",
          "aiSurface": "#2E2350",
          "aiInk": "#E6D4FF",
          "warningSurface": "#3D2A1E",
          "warningInk": "#FFCC94",
          "errorSurface": "#4A2437",
          "errorInk": "#FFC2CC",
          "faceLight": "#1A2B4D",
          "faceShade": "#111E39",
          "recessLight": "#13213F",
          "recessShade": "#07112A",
          "edgeLight": "#3D5A86",
          "edgeShade": "#050C1D",
          "highlight": "#8FB4FF24",
          "shade": "#01040CD9"
        }
      }
    },
    "priority": {
      "p0": {
        "hex": "#E5383B",
        "label": "Khẩn cấp",
        "shape": "hexagon",
        "pulseHz": 1
      },
      "p1": {
        "hex": "#7B3FF2",
        "label": "Cao",
        "shape": "diamond"
      },
      "p2": {
        "hex": "#0A6CFF",
        "label": "Vừa",
        "shape": "circle"
      },
      "p3": {
        "hex": "#6B8AB8",
        "label": "Thấp",
        "shape": "square"
      },
      "p4": {
        "hex": "#9AA5B8",
        "label": "Thông thường",
        "shape": "none"
      }
    },
    "typography": {
      "family": {
        "ui": "Be Vietnam Pro",
        "data": "Roboto Mono"
      },
      "heading": {
        "large": {
          "appPt": 28,
          "wallPt": 64,
          "weight": 700
        },
        "medium": {
          "appPt": 20,
          "wallPt": 40,
          "weight": 600
        }
      },
      "body": {
        "appPt": 16,
        "wallPt": 28,
        "weight": 400
      },
      "data": {
        "value": {
          "appMinPt": 16,
          "appMaxPt": 32,
          "wallMinPt": 32,
          "wallMaxPt": 96,
          "weight": 500
        }
      },
      "caption": {
        "appPt": 13,
        "wallPt": 22,
        "weight": 400
      }
    },
    "spacing": {
      "1": 4,
      "2": 8,
      "3": 12,
      "4": 16,
      "5": 24,
      "6": 32,
      "7": 48,
      "8": 64
    },
    "radius": {
      "icon": 2,
      "control": 10,
      "card": 18,
      "pill": 999
    },
    "border": {
      "default": 1,
      "highlight": 2,
      "focus": 3
    },
    "shadow": {
      "panel": "0 16px 48px -26px rgb(11 27 63 / 36%)",
      "frame": "11px 13px 24px -7px var(--shade), -9px -9px 20px -6px var(--highlight)",
      "raised": "6px 8px 13px -5px var(--shade), -4px -4px 11px -5px var(--highlight)",
      "control": "3px 4px 6px -2px var(--shade), -2px -2px 5px -1px var(--highlight)",
      "controlHover": "4px 6px 9px -2px var(--shade), -2px -2px 6px -1px var(--highlight)",
      "pressed": "inset 3px 4px 6px -2px var(--shade), inset -2px -2px 5px -1px var(--highlight)",
      "well": "inset 6px 7px 12px -3px var(--shade), inset -5px -5px 11px -2px var(--highlight)",
      "overlay": "12px 20px 40px -12px var(--shade)"
    },
    "icon": {
      "size": 24,
      "safeArea": 2,
      "stroke": 2,
      "linecap": "round",
      "variants": [
        "outline",
        "filled"
      ],
      "sheetColumns": 8,
      "sheetRows": 6
    },
    "layout": {
      "dashboard": {
        "columns": 12,
        "ratio": "16 / 9",
        "mapShare": 0.6
      },
      "mobile": {
        "columns": 4,
        "widthPt": 390,
        "heightPt": 844
      }
    },
    "motion": {
      "standard": 250,
      "microMin": 150,
      "microMax": 300,
      "trafficTransition": 600,
      "alertEnter": 300,
      "suggestionOpen": 250,
      "screenMin": 300,
      "screenMax": 500,
      "forecastOpacity": 0.4,
      "p0Hz": 1,
      "reduced": 0
    },
    "accessibility": {
      "contrastText": 4.5,
      "contrastUI": 3,
      "largeText": 1.5,
      "touchMin": 48,
      "resizeAA": 2,
      "focusOffset": 3
    }
  },
  "icons": [
    {
      "category": "vehicle",
      "id": "motorbike",
      "label": "Xe máy",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "car",
      "label": "Ô tô",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "bus",
      "label": "Xe buýt",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "metro",
      "label": "Metro",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "bicycle",
      "label": "Xe đạp",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "ambulance",
      "label": "Xe cấp cứu",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "fire-engine",
      "label": "Xe cứu hỏa",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "vehicle",
      "id": "delivery-truck",
      "label": "Xe tải giao hàng",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "junction",
      "label": "Nút giao",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "signal",
      "label": "Đèn tín hiệu",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "priority-lane",
      "label": "Làn ưu tiên",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "overpass",
      "label": "Cầu vượt",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "tunnel",
      "label": "Hầm",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "charging",
      "label": "Trạm sạc",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "infrastructure",
      "id": "park-ride",
      "label": "Bãi gửi xe",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Neo điểm chuyển xe máy sang metro, Hình 5.10"
    },
    {
      "category": "infrastructure",
      "id": "pedestrian-crossing",
      "label": "Vạch qua đường",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Chú giải chặng đi bộ, Hình 5.10"
    },
    {
      "category": "traffic",
      "id": "traffic-free",
      "label": "Thông thoáng",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "traffic",
      "id": "traffic-slow",
      "label": "Chậm",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "traffic",
      "id": "traffic-congested",
      "label": "Ùn tắc",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "traffic",
      "id": "traffic-stopped",
      "label": "Tê liệt",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "traffic",
      "id": "flood",
      "label": "Ngập",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "traffic",
      "id": "construction",
      "label": "Thi công",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "traffic",
      "id": "road-closed",
      "label": "Đường đóng",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Phân biệt đóng đường với mất dữ liệu, Hình 5.11"
    },
    {
      "category": "traffic",
      "id": "state-unknown",
      "label": "Chưa rõ trạng thái",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Bảo toàn UNKNOWN khi thiếu capacity, contract v1"
    },
    {
      "category": "event",
      "id": "collision",
      "label": "Va chạm",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "event",
      "id": "breakdown",
      "label": "Xe hỏng",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "event",
      "id": "crowd",
      "label": "Sự kiện đông người",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "event",
      "id": "heavy-rain",
      "label": "Mưa lớn",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "event",
      "id": "incident-report",
      "label": "Phản ánh sự cố",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Truy vết luồng báo cáo, Hình 5.15"
    },
    {
      "category": "event",
      "id": "work-zone",
      "label": "Vùng công tác",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Biểu diễn cảnh báo khu vực theo Hình 5.11"
    },
    {
      "category": "event",
      "id": "detour",
      "label": "Đi đường vòng",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Đổi lộ trình khi cảnh báo, Hình 5.11"
    },
    {
      "category": "event",
      "id": "alert-history",
      "label": "Lịch sử cảnh báo",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Nhật ký và truy nguyên cảnh báo, Hình 5.1"
    },
    {
      "category": "ai",
      "id": "forecast",
      "label": "Dự báo",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "ai",
      "id": "recommendation",
      "label": "Gợi ý",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "ai",
      "id": "digital-twin",
      "label": "Digital Twin",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "ai",
      "id": "sensor",
      "label": "Cảm biến",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "ai",
      "id": "data-quality",
      "label": "Chất lượng dữ liệu",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Nhãn dữ liệu thiếu hoặc giảm chất lượng"
    },
    {
      "category": "ai",
      "id": "confidence",
      "label": "Mức tin cậy",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Đi cùng gợi ý có điều kiện, Hình 5.2"
    },
    {
      "category": "ai",
      "id": "clock",
      "label": "Thời gian mô phỏng",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Phân biệt thời gian mô phỏng và UTC"
    },
    {
      "category": "ai",
      "id": "replay",
      "label": "Phát lại",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Nhận diện chế độ ghi lại, Hình 5.4"
    },
    {
      "category": "privacy",
      "id": "mock-shield",
      "label": "Khiên VNeID (mock)",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "privacy",
      "id": "lock",
      "label": "Ổ khóa",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "privacy",
      "id": "anonymity",
      "label": "Ẩn danh",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "privacy",
      "id": "consent",
      "label": "Đồng thuận",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "privacy",
      "id": "delete-data",
      "label": "Xóa dữ liệu",
      "status": "SOURCE_REQUIRED",
      "rationale": "BC 5.3, Hình 5.16"
    },
    {
      "category": "privacy",
      "id": "access-log",
      "label": "Nhật ký truy cập",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Hình 5.13 cần hiển thị nguồn và thời điểm"
    },
    {
      "category": "privacy",
      "id": "revoke-consent",
      "label": "Rút đồng thuận",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Ánh xạ chức năng revoke của API mock"
    },
    {
      "category": "privacy",
      "id": "guest",
      "label": "Chế độ khách",
      "status": "PROPOSED_EXTENSION",
      "rationale": "Điều hướng tiếp mà không cấp consent"
    }
  ],
  "contrast": [
    {
      "theme": "light",
      "fg": "ink",
      "bg": "canvas",
      "ratio": 13.73,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "ink",
      "bg": "surface",
      "ratio": 14.9,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "muted",
      "bg": "surface",
      "ratio": 6.28,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "muted",
      "bg": "canvas",
      "ratio": 5.79,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "muted",
      "bg": "mutedSurface",
      "ratio": 5.51,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "onPrimary",
      "bg": "primaryBg",
      "ratio": 7.4,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "aiInk",
      "bg": "aiSurface",
      "ratio": 8.47,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "warningInk",
      "bg": "warningSurface",
      "ratio": 7.2,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "errorInk",
      "bg": "errorSurface",
      "ratio": 7.42,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "focus",
      "bg": "surface",
      "ratio": 5.88,
      "minimum": 3
    },
    {
      "theme": "light",
      "fg": "focus",
      "bg": "canvas",
      "ratio": 5.42,
      "minimum": 3
    },
    {
      "theme": "light",
      "fg": "controlBorder",
      "bg": "surface",
      "ratio": 3.92,
      "minimum": 3
    },
    {
      "theme": "light",
      "fg": "ink",
      "bg": "well",
      "ratio": 12.83,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "muted",
      "bg": "well",
      "ratio": 5.41,
      "minimum": 4.5
    },
    {
      "theme": "light",
      "fg": "controlBorder",
      "bg": "canvas",
      "ratio": 3.61,
      "minimum": 3
    },
    {
      "theme": "dark",
      "fg": "ink",
      "bg": "canvas",
      "ratio": 16.65,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "ink",
      "bg": "surface",
      "ratio": 14.56,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "muted",
      "bg": "surface",
      "ratio": 9.1,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "muted",
      "bg": "canvas",
      "ratio": 10.41,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "muted",
      "bg": "mutedSurface",
      "ratio": 7.99,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "onPrimary",
      "bg": "primaryBg",
      "ratio": 10.12,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "aiInk",
      "bg": "aiSurface",
      "ratio": 10.34,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "warningInk",
      "bg": "warningSurface",
      "ratio": 9.25,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "errorInk",
      "bg": "errorSurface",
      "ratio": 8.66,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "focus",
      "bg": "surface",
      "ratio": 9.46,
      "minimum": 3
    },
    {
      "theme": "dark",
      "fg": "focus",
      "bg": "canvas",
      "ratio": 10.82,
      "minimum": 3
    },
    {
      "theme": "dark",
      "fg": "controlBorder",
      "bg": "surface",
      "ratio": 5.59,
      "minimum": 3
    },
    {
      "theme": "dark",
      "fg": "ink",
      "bg": "well",
      "ratio": 16.24,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "muted",
      "bg": "well",
      "ratio": 10.15,
      "minimum": 4.5
    },
    {
      "theme": "dark",
      "fg": "controlBorder",
      "bg": "canvas",
      "ratio": 6.39,
      "minimum": 3
    }
  ],
  "cvd": {
    "primary": {
      "protan": "#0080FF",
      "deutan": "#006CFC",
      "tritan": "#0092AB"
    },
    "night": {
      "protan": "#061F40",
      "deutan": "#001B3E",
      "tritan": "#00242A"
    },
    "white": {
      "protan": "#FFFFFF",
      "deutan": "#FFFFFF",
      "tritan": "#FFFFFF"
    },
    "ai": {
      "protan": "#006CF7",
      "deutan": "#0065EF",
      "tritan": "#537096"
    },
    "warning": {
      "protan": "#A18E00",
      "deutan": "#C1AC13",
      "tritan": "#FF5B69"
    },
    "slate": {
      "protan": "#798CBA",
      "deutan": "#7085B7",
      "tritan": "#50949A"
    },
    "neutral": {
      "protan": "#9FA6B9",
      "deutan": "#9CA3B8",
      "tritan": "#93A9AB"
    },
    "free": {
      "protan": "#C0BAA4",
      "deutan": "#ABABA8",
      "tritan": "#00C9BD"
    },
    "slow": {
      "protan": "#E1C724",
      "deutan": "#EED644",
      "tritan": "#FFB6AD"
    },
    "congested": {
      "protan": "#A18E00",
      "deutan": "#C1AC13",
      "tritan": "#FF5B69"
    },
    "stopped": {
      "protan": "#6D6339",
      "deutan": "#988834",
      "tritan": "#FC003B"
    },
    "p0": {
      "protan": "#6D6339",
      "deutan": "#988834",
      "tritan": "#FC003B"
    },
    "p1": {
      "protan": "#006CF7",
      "deutan": "#0065EF",
      "tritan": "#537096"
    },
    "p2": {
      "protan": "#0080FF",
      "deutan": "#006CFC",
      "tritan": "#0092AB"
    },
    "p3": {
      "protan": "#798CBA",
      "deutan": "#7085B7",
      "tritan": "#50949A"
    },
    "p4": {
      "protan": "#9FA6B9",
      "deutan": "#9CA3B8",
      "tritan": "#93A9AB"
    }
  },
  "components": {
    "Điều khiển": [
      [
        "primary-button",
        "Nút chính",
        "Thực hiện trong mô phỏng",
        "run"
      ],
      [
        "secondary-button",
        "Nút phụ",
        "Mô phỏng trước",
        "run"
      ],
      [
        "icon-button",
        "Nút biểu tượng",
        "Phát lại",
        "replay"
      ],
      [
        "toggle",
        "Công tắc",
        "Lớp dự báo",
        "forecast"
      ],
      [
        "checkbox",
        "Hộp kiểm",
        "Chỉ hiện nút giao",
        "map"
      ],
      [
        "radio",
        "Nút chọn",
        "Bản ghi",
        "replay"
      ],
      [
        "dropdown",
        "Danh sách chọn",
        "Mạng mô phỏng",
        "network"
      ],
      [
        "slider",
        "Thanh trượt",
        "Thời điểm mô phỏng",
        "events"
      ],
      [
        "tab",
        "Tab",
        "Tổng quan",
        "dashboard"
      ],
      [
        "search",
        "Tìm kiếm",
        "Tìm mã nút giao",
        "map"
      ]
    ],
    "Thông tin": [
      [
        "kpi-card",
        "Thẻ KPI",
        "Tốc độ trung bình",
        "dashboard"
      ],
      [
        "status-badge",
        "Nhãn trạng thái",
        "Bản ghi mô phỏng",
        "events"
      ],
      [
        "priority-badge",
        "Nhãn mức ưu tiên",
        "P2 · Vừa",
        "dpla"
      ],
      [
        "alert-card",
        "Thẻ cảnh báo",
        "Nguồn cảnh báo chưa khả dụng",
        "events"
      ],
      [
        "ai-recommendation-card",
        "Thẻ đề xuất AI",
        "Xem lý do trước khi mô phỏng",
        "forecast"
      ],
      [
        "data-card",
        "Thẻ dữ liệu",
        "Nguồn dữ liệu",
        "capabilities"
      ],
      [
        "metric-comparison",
        "So sánh chỉ số",
        "Cùng mạng, seed và tải",
        "twin"
      ],
      [
        "data-table",
        "Bảng dữ liệu",
        "Luồng sự kiện",
        "events"
      ],
      [
        "tooltip",
        "Chú giải nhanh",
        "Giải thích độ phủ",
        "forecast"
      ],
      [
        "legend",
        "Chú giải",
        "Trạng thái giao thông",
        "map"
      ]
    ],
    "Giao thông": [
      [
        "traffic-status-indicator",
        "Chỉ báo giao thông",
        "Chậm",
        "map"
      ],
      [
        "traffic-flow-legend",
        "Chú giải dòng xe",
        "Lớp giao thông",
        "map"
      ],
      [
        "lane-state-indicator",
        "Chỉ báo làn",
        "DPLA chỉ có ở fixture",
        "dpla"
      ],
      [
        "traffic-signal-state",
        "Trạng thái đèn",
        "Đèn đỏ",
        "events"
      ],
      [
        "vehicle-icon",
        "Biểu tượng xe",
        "Xe máy",
        "events"
      ],
      [
        "route-card",
        "Thẻ tuyến",
        "Nhanh nhất",
        "routing"
      ],
      [
        "forecast-indicator",
        "Chỉ báo dự báo",
        "H15 · Độ phủ chưa rõ",
        "forecast"
      ],
      [
        "simulation-timeline",
        "Timeline mô phỏng",
        "Khung thời gian bản ghi",
        "replay"
      ]
    ],
    "AI và dữ liệu": [
      [
        "ai-suggestion",
        "Gợi ý AI",
        "Xem đề xuất",
        "forecast"
      ],
      [
        "ai-confidence-indicator",
        "Độ tin cậy AI",
        "Chưa có mức tin cậy",
        "forecast"
      ],
      [
        "ai-explanation",
        "Giải thích AI",
        "Thiếu quan sát phù hợp",
        "forecast"
      ],
      [
        "forecast-status",
        "Trạng thái dự báo",
        "Không khả dụng",
        "forecast"
      ],
      [
        "model-availability",
        "Model khả dụng",
        "H30/H60 bị chặn",
        "models"
      ],
      [
        "data-quality-indicator",
        "Chất lượng dữ liệu",
        "Phạm vi mô phỏng",
        "events"
      ]
    ],
    "Quyền riêng tư": [
      [
        "consent-toggle",
        "Đồng thuận theo phạm vi",
        "Chia sẻ lịch trình (mock)",
        "consent"
      ],
      [
        "privacy-information-row",
        "Dòng thông tin riêng tư",
        "Phạm vi lịch trình",
        "consent"
      ],
      [
        "access-log-item",
        "Dòng nhật ký truy cập",
        "Nhật ký chưa khả dụng",
        "consent"
      ],
      [
        "data-delete-confirmation",
        "Xác nhận xóa dữ liệu",
        "Chưa hỗ trợ xóa toàn bộ",
        "consent"
      ],
      [
        "mock-verification-badge",
        "Xác minh mock",
        "Phiên minh họa",
        "mock"
      ]
    ],
    "Trạng thái hệ thống": [
      [
        "loading",
        "Đang tải",
        "Đang đọc bản ghi",
        "events"
      ],
      [
        "empty",
        "Rỗng",
        "Chưa có bản ghi",
        "replay"
      ],
      [
        "error",
        "Lỗi",
        "Không đọc được dữ liệu",
        "replay"
      ],
      [
        "offline",
        "Ngoại tuyến",
        "Không kết nối được backend",
        "capabilities"
      ],
      [
        "unavailable",
        "Không khả dụng",
        "Thiếu dữ liệu đã xác minh",
        "capabilities"
      ],
      [
        "blocked",
        "Bị chặn",
        "Nằm ngoài phạm vi đã duyệt",
        "capabilities"
      ],
      [
        "success",
        "Thành công",
        "Đã xác minh bản ghi",
        "replay"
      ]
    ]
  }
};
