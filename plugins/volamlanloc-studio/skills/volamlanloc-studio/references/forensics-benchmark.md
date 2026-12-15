# Hồ Sơ Giải Phẫu & Suy Luận Phương Pháp Kênh Gốc — "Võ Lâm Lăn Lóc"

```json
{
  "schema_version": "3.0-dual-skill",
  "suite_slug": "volamlanloc",
  "scriptwriter_skill_name": "volamlanloc-scriptwriter",
  "studio_skill_name": "volamlanloc-studio",
  "skill_name": "volamlanloc-studio",
  "channel_name": "Võ Lâm Lăn Lóc",
  "channel_urls": [
    "https://www.youtube.com/@VoLamLanLoc"
  ],
  "cited_source_domains": [],
  "description_triggers": [
    "làm video phong cách kênh Võ Lâm Lăn Lóc",
    "viết kịch bản và dựng clip kiểu volamlanloc"
  ],
  "creator_methodology": {
    "workflow_mode": "pure_code_canvas",
    "target_episode_format": "longform_10_54m",
    "diagnosis_confidence": 0.99,
    "ranked_candidates": [
      {
        "mode": "comic_panel_recap",
        "weight": 0.613
      },
      {
        "mode": "press_broll_documentary",
        "weight": 0.085
      },
      {
        "mode": "pure_code_canvas",
        "weight": 0.056
      },
      {
        "mode": "ai_generative_story",
        "weight": 0.049
      }
    ],
    "scriptwriter_methodology": "Đọc nguyên tác tiểu thuyết kiếm hiệp Kim Dung / dã sử Trung Quốc (đối chiếu chính sử & bản phim truyền hình quen thuộc ở Việt Nam) -> Lập Sổ Cái Nhân–Quả & Danh Bạ Đồng Bộ Nhân Vật (`character_cast_ledger.json`: tên chuẩn Hán-Việt, phe phái, binh khí, biến đổi ngoại hình theo tuổi/giai đoạn) -> Viết lời bình xưng 'mình - bạn' tốc độ 238–242 âm tiết/phút, câu gọn trung vị 17 từ, pha hài tỉnh bơ hiện đại, mật độ đều 1.00:1.00:1.00 từ đầu tới cuối, kết bằng giải nghĩa tên truyện + 1 câu hỏi tranh luận mở.",
    "how_creator_actually_produces": "100% Hoạt Hình Lật Đật Vector/SVG Tham Số Hóa (`1920x1080 @ 24fps`): Mỗi nhân vật là một Rig Con Lật Đật SVG khóa cứng trong `character_bible.json` (đầu tròn má hồng, mắt chớp/biểu cảm ^ ^ / O O / \\ / / X X, râu/tóc/mũ miện theo triều đại, thân hình thang không tay chân mặc Hán phục hoặc giáp vảy, bàn tay tròn cầm binh khí đặc trưng, bảng tên cuốn thư nổi trên đầu) đặt trên 8 sân khấu 2D phẳng (giấy cổ #D4A875, cung điện, cổng thành, chiến trường thảo nguyên, rừng hạnh/vách núi, ngục tối mưa rơi, thẻ xếp hạng Top 10, bậc thang cấp bậc Zero-Spoiler dấu ?). Nghiêng lắc lật đật quanh trục đáy (50%, 96%), nhép miệng theo giọng đọc, chữ micro-beat 2–5 từ viền đậm ở đỉnh/đáy (KHÔNG hardsub nguyên câu), nhạc nền đa tâm trạng kiểu Kevin MacLeod auto-duck -10.7 dB ở chuẩn -14.0 LUFS.",
    "visual_drawing_vs_sourcing_split": "100% Vẽ bằng Vector/SVG Rig Con Lật Đật đồng bộ nhân vật tuyệt đối xuyên suốt 30–54 phút và xuyên suốt vũ trụ Kim Dung + Sân khấu 2D phẳng bằng code.",
    "cold_open_is_multi_material": false,
    "zero_spoiler_speak_to_reveal": true,
    "expected_user_input": "Tên bộ tiểu thuyết kiếm hiệp / dã sử, nhân vật, môn phái hoặc chủ đề bảng xếp hạng Top N Kim Dung.",
    "source_modules": [
      "wuxia_character_bible_and_svg_lat_dat_rig_engine",
      "zero_spoiler_staircase_and_ranking_stage_renderer"
    ],
    "diagnostic_evidence": [
      "Phát hiện tranh nét mực/khung truyện (0%) hoặc tiêu đề truyện tranh -> Chủ kênh đọc trang truyện gốc lập Sổ cái Nhân–Quả (Script-First + Accordion Pacing), sau đó cắt panel XY-Cut & xóa bóng thoại bằng OCR."
    ]
  },
  "content_pillars": [
    {
      "id": "narrative_story_recap",
      "name": "Kể Chuyện / Tóm Tắt Cốt Truyện Liền Mạch Nhân–Quả",
      "when_to_use": "Khung 2167–11789 từ (~1889.0s)",
      "core_scenes": [
        "codeCanvasDiagram",
        "progressiveFlowBoard",
        "dataChart",
        "vsDuel",
        "statementCard"
      ]
    },
    {
      "id": "corporate_origin_crisis_dossier",
      "name": "Hồ Sơ Doanh Nghiệp, Nguồn Cội Sáng Lập & Biến Cố Domino",
      "when_to_use": "Khung 7994–10356 từ (~2313.0s)",
      "core_scenes": [
        "codeCanvasDiagram",
        "progressiveFlowBoard",
        "dataChart",
        "vsDuel",
        "statementCard"
      ]
    }
  ],
  "format": {
    "width": 1920,
    "height": 1080,
    "fps": 24,
    "crf": 17,
    "orientation": "landscape_16_9",
    "min_hero_image_width_px": 1180
  },
  "source_strategy_locks": {
    "measured_video_broll_share": 0.0,
    "measured_still_photo_share": 0.0,
    "measured_code_graphic_share": 1.0,
    "measured_flat_drawn_share": 0.902,
    "measured_neobrutal_card_share": 0.0,
    "min_video_broll_scene_ratio": 0.0,
    "forbid_external_photos_in_pure_canvas": true,
    "require_live_repo_screenshot_when_github_cited": false,
    "opening_zero_repeat_scenes": 12,
    "forbid_broll_clip_overrun_or_boomerang": true,
    "max_continuous_film_clip_sec": 14.0,
    "forbid_burned_subtitles_in_broll": true,
    "require_verified_article_urls": true
  },
  "pacing_locks": {
    "hook_beat_sec": 0.92,
    "body_beat_sec": 1.75,
    "max_static_hold_sec": 4.0,
    "max_words_per_beat": 22,
    "hard_cut_share": 1.0,
    "flash_share": 0.15,
    "wipe_share": 0.05,
    "visual_lead_sec": 0.165,
    "zero_spoiler_speak_to_reveal": true
  },
  "design_tokens": {
    "theme_surface_style": "editorial_dark_canvas",
    "bg_primary": "#D5AB78",
    "bg_surface": "#202124",
    "accent_primary": "#B97837",
    "accent_secondary": "#FF3B30",
    "text_primary": "#F5F7FA",
    "text_muted": "#9AA4B2",
    "heading_font": "'Segoe UI', 'Be Vietnam Pro', Arial, sans-serif",
    "body_font": "'Segoe UI', Roboto, Arial, sans-serif",
    "hardsub_enabled": false,
    "persistent_brand_header": false,
    "brand_header_title": "VÕ LÂM LĂN LÓC",
    "brand_header_tag": "STUDIO",
    "target_onscreen_words_median": 1.0,
    "watermark_text": "",
    "thumbnail_border_hex": "#B97837"
  },
  "audio_locks": {
    "use_aroll_native_voice_when_provided": false,
    "default_voice": "vieneu:Adam",
    "edge_fallback_voice": "vi-VN-NamMinhNeural",
    "tts_rate": "+5%",
    "target_syllables_per_min": 242.4,
    "voice_f0_benchmark_hz": 138.8,
    "clause_pause_sec": 0.07,
    "sentence_pause_sec": 0.35,
    "scene_pause_sec": 0.48,
    "has_bgm": true,
    "bgm_bpm": 104.2,
    "bgm_key": "F minor",
    "bgm_under_voice_db": -23.5,
    "bgm_bumper_db": -12.5,
    "sfx_mode": "organic_filtered_foley_48k",
    "sfx_volume_db": -27.5,
    "target_lufs": -14.1
  },
  "script_dna": {
    "discovered_archetypes": [
      {
        "id": "narrative_story_recap",
        "name": "Kể Chuyện / Tóm Tắt Cốt Truyện Liền Mạch Nhân–Quả",
        "sample_count": 7,
        "min_words": 2167,
        "max_words": 11789,
        "median_words": 7246,
        "median_duration_sec": 1889.0,
        "example_titles": [
          "Tóm Tắt Toàn Bộ Nhạc Phi Truyện Trong 31 Phút",
          "Tóm Tắt Toàn Bộ Lộc Đỉnh Ký Trong 26 Phút",
          "Tóm Tắt Toàn Bộ Thần Điêu Đại Hiệp Trong 40 Phút"
        ]
      },
      {
        "id": "corporate_origin_crisis_dossier",
        "name": "Hồ Sơ Doanh Nghiệp, Nguồn Cội Sáng Lập & Biến Cố Domino",
        "sample_count": 1,
        "min_words": 7994,
        "max_words": 10356,
        "median_words": 9084,
        "median_duration_sec": 2313.0,
        "example_titles": [
          "Tóm Tắt Toàn Bộ Anh Hùng Xạ Điêu Trong 39 Phút"
        ]
      }
    ],
    "self_pronoun": "mình",
    "audience_vocatives": [
      "bạn",
      "anh em",
      "mọi người",
      "anh chị"
    ],
    "colloquial_connectors": [
      "lúc này",
      "thế là",
      "đúng lúc đó",
      "đáng sợ hơn",
      "nhưng mà",
      "ngay lập tức",
      "rốt cuộc",
      "nói cách khác",
      "thế nhưng",
      "vậy là",
      "nghịch lý",
      "vì thế"
    ],
    "regional_particles": [
      "luôn",
      "nhé",
      "cực kỳ",
      "đo đất"
    ],
    "max_sentence_words": 32,
    "median_sentence_words_target": 17.0,
    "rehook_questions_per_min": 0.21,
    "numeric_anchors_per_min": 0.63,
    "data_evidence_sentence_share": 0.046,
    "preserved_domain_terms": [
      "github",
      "repo",
      "sao trên github",
      "token",
      "prompt"
    ],
    "cta_policy": "concise_verdict_aftertaste_outro",
    "opening_ritual_steps": [
      "Nhịp 1: Vào thẳng con số nghịch lý / nỗi đau thực chiến ngay giây đầu tiên (0 lời chào rườm rà).",
      "Nhịp 2: Đưa bằng chứng trực quan khớp đúng phương pháp sản xuất của kênh gốc.",
      "Nhịp 3: Nêu câu hỏi / cấu trúc dẫn dắt mở thẳng vào mạch giải phẫu chính."
    ],
    "outro_signature": "Trao giá trị trực tiếp / câu hỏi thảo luận mở + thuyết phục Like/Bình luận/Theo dõi tự nhiên (0 #fyp/#viral).",
    "forbidden_phrases_regex": [
      "\\bxin\\s+chào\\s+quý\\s+vị\\s+và\\s+các\\s+bạn\\b",
      "\\btóm\\s+lại\\s+chúng\\s+ta\\s+có\\s+thể\\s+thấy\\b"
    ],
    "rewrite_examples": [
      {
        "bad_textbook": "Xin chào quý vị và các bạn, hôm nay chúng ta sẽ cùng tìm hiểu về...",
        "good_channel_voice": "Ít ai ngờ thứ miễn phí ngay trước mắt này lại xử lý gọn việc tốn cả buổi chỉ trong vài chục giây."
      },
      {
        "bad_textbook": "Kho mã này có 18.000 ngôi sao và giúp tiết kiệm lượng chữ tiêu tốn.",
        "good_channel_voice": "Repo này đã vượt 18.000 sao trên GitHub và cắt giảm tới 43% lượng token tiêu hao."
      }
    ],
    "pronunciation_map": {
      "AI": "A I",
      "UI": "U I",
      "UX": "U Ích",
      "CEO": "Xi I Ô",
      "API": "Ây Pi Ai"
    },
    "verbatim_gold_samples": [
      {
        "video_id": "01_AYmvYXLeMck",
        "title": "Tóm Tắt Toàn Bộ Nhạc Phi Truyện Trong 31 Phút",
        "duration_sec": 1889.0,
        "word_count": 7246,
        "verbatim_hook": "kinh thành Lâm An nhà Tống rộn tiếng pháo đón năm mới. Cách đó không xa, trong một cái đình nhỏ của nhà ngục tên là Phong Ba, một vị đại tướng bị giết mà không có lấy một tội danh rõ ràng. Vài tháng trước, ông còn đánh cho quân Kim chạy dài, chỉ chờ tiến lên phương Bắc đón hai vị vua bị bắt về.",
        "verbatim_body_core": "Không, bạn không nghe nhầm. Theo chuyện, một hôm Phật tổ Như Lai giảng kinh ở Đại Lôi Âm Tự, chư Phật Bồ Tát ngồi nghe im phăng phắc. Giữa lúc trang nghiêm nhất, con nữ thổ bức, một con dơi đất tu thành tinh, lỡ đánh ra một cái rắm. Trên đỉnh tòa sen có một con chim thần tên là Đại Bàng Kim Xí Minh Vương, tức chim đại bàng cánh vàng. Thấy con dơi làm ô uế pháp hội, đại bàng mổ cho một phát chết tươi. Phật tổ phán, con dơi có lỗi thật, nhưng ngươi sát sinh ngay trước mặt ta thì cũng phạm giới. Đại bàng bị đày xuống trần gian trả nợ. Hồn con dơi cũng đầu thai xuống dưới, sau này thành một người đàn bà họ Vương.",
        "verbatim_outro": "Dân gian còn kể, món bánh quẩy chiên mà sáng nào mình cũng chấm với phở, ở Trung Quốc có tên là du tạc cối, nghĩa là bỏ Tần Cối vào chảo dầu mà Hai sợi bột dính vào nhau là hai vợ chồng hắn. Đó chỉ là chuyện truyền miệng, nhưng từ mai cắn miếng quẩy, có khi bạn lại nhớ tới Tần Cối. Nếu thấy video hay, cho mình một like nhé. Bình luận cho mình biết, theo bạn ai chịu trách nhiệm lớn nhất cho cái chết của Nhạc Phi? Tần Cối là kẻ bày mưu hay vua Cao Tông là người ra lệnh? Riêng mình thì vẫn nhớ hình ảnh bà mẹ nghèo năm ấy, không có giấy bút, bẻ càn"
      },
      {
        "video_id": "02_m1pwV5RfbVI",
        "title": "Tóm Tắt Toàn Bộ Lộc Đỉnh Ký Trong 26 Phút",
        "duration_sec": 1577.0,
        "word_count": 6443,
        "verbatim_hook": "Dung, có một người không biết võ công, không biết chữ, nói dối như cuội, tham tiền, mê gái và cả đời chưa từng thắng ai một trận đàng hoàng. Vậy mà người đó được hoàng đế Khang Hi coi là bạn thân nhất, được Thiên Địa Hội phong làm hương chủ, được giáo phái Thần Long phong làm sứ giả, được phong tước",
        "verbatim_body_core": "Ở Chiết Giang có nhà họ Trang giàu có, người con trai biên soạn một cuốn sử nhà Minh, trong sách vẫn dùng niên hiệu của nhà Minh. Một viên tri huyện bị cách chức tên là Ngô Chi Vinh đem cuốn sách đi tố cáo để lập công. Thế là một vụ văn tự ngục nổ ra. Cả nhà họ Trang bị giết, người biên soạn, người bán sách, họ hàng, thậm chí người đọc sách cũng bị liên lụy. Chỉ vì mấy dòng chữ mà bao nhiêu người mất mạng. Chuyện mở đầu bằng không khí ngột ngạt ấy để người đọc hiểu vì sao người Hán thời đó căm nhà Thanh đến vậy. Vua Thanh lúc này là Khang Hi, mới chừng 14 tuổi. Vua còn nhỏ nên mọi quyền hành nằm trong tay đại thần phụ chính Ngao Bái, được gọi là dũng sĩ số một của người Mãn Châu, vừa khỏe vừa ngang, coi ông vua",
        "verbatim_outro": "Ở chương đầu truyện chính nho sĩ Lã Lưu Lương giảng cho con trai nghe hai chữ này. Cả bộ truyện là cuộc tranh giành con hươu và cái đỉnh giữa nhà Thanh, Thiên Địa Hội, Mộc Vương Phủ, Ngô Tam Quế, Thần Long Giáo. Và người được phong là Lộc Đỉnh Công lại là kẻ duy nhất chẳng hề muốn tranh giành gì cả. Lộc Đỉnh Ký là chuyện cuối cùng của Kim Dung và cũng là chuyện ngược đời nhất, không có đại hiệp, không có tuyệt thế võ công, chỉ có một thằng nhóc sống sót giữa chốn quyền lực bằng cái miệng và cái tình. Nếu thấy hay thì cho mình một like và bình l"
      },
      {
        "video_id": "03_JanJ4xuTSP8",
        "title": "Tóm Tắt Toàn Bộ Thần Điêu Đại Hiệp Trong 40 Phút",
        "duration_sec": 2444.0,
        "word_count": 9897,
        "verbatim_hook": "Trường Nhai, có một người đàn ông cụt tay đứng nhìn xuống vực sâu không thấy đáy. Bên cạnh anh là một con chim điêu khổng lồ, xấu đến mức nhìn một lần là nhớ cả đời. Anh đã chờ ở đây suốt 16 năm chỉ vì một dòng chữ khắc trên đá. Người viết dòng chữ ấy hẹn 16 năm sau sẽ gặp lại. Hôm nay là ngày hẹn nhưng trời tối rồi mà vẫn không thấy ai.",
        "verbatim_body_core": "10 năm trước, Lý Mạc Sầu yêu một chàng trai tên Lục Triển Nguyên. Anh ta lại bỏ cô để cưới một cô gái khác. Từ đó Lý Mạc Sầu căm hận tất cả những ai có tình yêu. Đúng chuẩn người chơi hệ tôi không vui thì đừng ai vui. Trước khi ra tay, Lý Mạc Sầu in những dấu bàn tay đỏ như máu lên cửa nhà họ Lục. Mỗi dấu là một mạng người cô định lấy. Đây là kiểu gửi thông báo trước của nữ ma đầu. Đọc xong thì cả nhà chỉ còn biết ngồi đếm ngón tay.",
        "verbatim_outro": "trọn vẹn tới phút cuối. Thần Điêu Đại Hiệp là câu chuyện về một tình yêu bị cả thiên hạ phản đối nhưng hai con người vẫn chọn nhau tới cùng. Nếu thấy hay thì cho mình một like và bình luận xem bạn thích bản phim Thần Điêu nào nhất nhé. Nếu Quách Tĩnh là người hiệp sĩ vì nước vì dân thì Dương Quá là người hiệp sĩ của chính trái tim mình. Kim Dung không bắt ai phải chọn đúng sai, chỉ để người đọc tự thấy rằng cả hai đều đáng ngưỡng mộ theo cách riêng. Và nếu có ai hỏi thế gian tình ái là gì mà khiến người ta sống chết có nhau thì có lẽ câu trả lờ"
      },
      {
        "video_id": "04_ToK87r_9DH0",
        "title": "Tóm Tắt Toàn Bộ Anh Hùng Xạ Điêu Trong 39 Phút",
        "duration_sec": 2313.0,
        "word_count": 9084,
        "verbatim_hook": "Điêu Hiệp Lữ và toàn bộ Ỷ Thiên Đồ Long Ký trên kênh mình thì hôm nay là mảnh ghép cuối cùng và cũng là mảnh ghép đầu Bộ ba Xạ Điêu của Kim Dung gồm ba chuyện nối nhau, Anh Hùng Xạ Điêu, rồi Thần Điêu Hiệp Lữ, rồi Ỷ Thiên Đồ Long Ký. Kênh mình lỡ làm phần hai và phần ba trước, giờ mới quay lại kể phần một.",
        "verbatim_body_core": "Đây là bộ truyện đưa tên tuổi ông lên hàng đầu trong làng kiếm hiệp. Chuyện bắt đầu vào thời Nam Tống. Lúc này phương bắc đã rơi vào tay nước Kim. Hai vua Tống là Huy Tống và Khâm Tống bị bắt sang đất Kim từ mấy chục năm trước trong sự kiện gọi là Nỗi nhục Tĩnh Khang. Ở thôn Ngưu Gia gần thành Lâm An có hai anh em kết nghĩa sống cạnh nhau. Một người là Quách Khiếu Thiên, hậu duệ của một hảo hán Lương Sơn Bạc. Người kia là Dương Thiết Tâm, con cháu của Dương Tái Hưng, một danh tướng dưới quyền Nhạc Phi. Quách Khiếu Thiên có vợ là Lý Bình, Dương Thiết Tâm có vợ là Bao Tích Nhược, một người hiền lành, thương cả con gà con chó.",
        "verbatim_outro": "Nếu bạn từng xem bản khác thấy hơi khác thì đó là lý do. Phim thì có rất nhiều bản, bản năm 83 với ông Mỹ Linh, bản 2003 với Lý Á Bằng và Châu Tấn, bản 2017 với Dương Húc Văn và Lý Nhất Đồng. Bản nào cũng có fan riêng. Đó là toàn bộ Anh Hùng Xạ Điêu, phần đầu của bộ ba Xạ Điêu. Giờ thì kênh mình đã có đủ cả ba phần. Bạn có thể xem theo thứ tự Xạ Điêu, Thần Điêu rồi Ỷ Thiên để thấy trọn 100 Năm Giang Hồ. Nếu thấy video hay thì cho mình một like nhé và bình luận cho mình biết trong ba nam chính Quách Tĩnh, Dương Quá và Trương Vô Kỵ bạn thích ai n"
      },
      {
        "video_id": "05_dDhfRrxlscs",
        "title": "Tóm Tắt Toàn Bộ Tiếu Ngạo Giang Hồ Trong 37 Phút",
        "duration_sec": 2225.0,
        "word_count": 8879,
        "verbatim_hook": "đàn ông bị thương nặng ngồi đối diện nhau. Một người cầm đàn cầm, một người cầm ống tiêu. Một người là cao thủ chính phái, người kia là trưởng lão ma giáo. Cả giang hồ đang truy sát họ chỉ vì một tội là dám làm bạn với nhau. Họ hợp tấu một khúc nhạc lần cuối rồi cùng nhắm mắt. Khúc nhạc đó tên là Tiếu Ngạo Giang Hồ, nghĩa là cười ngạo nghễ giữa giang hồ.",
        "verbatim_body_core": "Chuyện này dài và đông nhân vật lắm nên bạn cứ thong thả kiếm gì đó nhâm nhi rồi nghe mình kể. À, nếu bạn mới ghé lần đầu thì bấm đăng ký kênh Võ Lâm Lăn Lóc giúp mình nhé. Ở đây chuyên kể trọn bộ truyện kiếm hiệp. Còn giờ thì trước khi kể, mình phải nói sơ cái bản đồ giang hồ một chút đã. Trước tiên phải biết giang hồ trong truyện chia làm hai phe. Phe chính phái có Thiếu Lâm, Võ Đang và một liên minh gọi là Ngũ Nhạc Kiếm Phái, gồm năm phái kiếm trên năm ngọn núi lớn. Đó là Tung Sơn, Thái Sơn, Hành Sơn, Hoa Sơn và Hằng Sơn. Lưu ý Hành Sơn với Hằng Sơn là hai phái khác nhau nhé.",
        "verbatim_outro": "Và ở giữa tất cả là Lệnh Hồ Xung, người duy nhất chẳng muốn gì cả, chỉ muốn được tự do, có rượu ngon, có người mình yêu và một khúc nhạc hay. Kim Dung viết chuyện này đúng lúc ở Trung Quốc đang có những cuộc tranh giành quyền lực rất dữ dội nên đọc lại bây giờ ai cũng thấy hình bóng của những Nhạc Bất Quần ngoài đời thật. Nếu thấy video hay cho mình một like nhé. Và bình luận cho mình biết, nếu là Lệnh Hồ Sung, bạn sẽ chọn tiểu sư muội Nhạc Linh San hay Thánh cô Nhậm Doanh Doanh. Còn mình thì vẫn nhớ hai người đàn ông trên ngọn núi hoang hôm ấy"
      },
      {
        "video_id": "06_tNIM03GAMto",
        "title": "Tất Cả Cấp Bậc Cái Bang Trong Truyện Kim Dung – Từ Đệ Tử Không Túi Lên Bang Chủ",
        "duration_sec": 1124.0,
        "word_count": 4402,
        "verbatim_hook": "Tống Triết Tông. Mấy trăm người ăn mày ngồi kín mặt đất, ai cũng đeo trên lưng mấy cái túi vải. Người đứng giữa là bang chủ của họ, Kiều Phong, cao thủ mà cả giang hồ phải nể. Vừa rồi bốn vị trưởng lão trong bang làm phản, bị Kiều Phong dẹp gọn trong chớp mắt. Theo luật, tội này phải chết. Kiều Phong không giết ai cả, ông cầm dao tự đâm vào vai mình bốn nhát, mỗi nhát đổi lấy một mạng trưởng lão.",
        "verbatim_body_core": "Vì Cái Bang xuất hiện xuyên suốt cả ba bộ, kéo dài mấy trăm năm. Phim mỗi bản dựng một kiểu, nên chỗ nào phim khác truyện mình sẽ nói. Cuối video mình kể thêm chuyện ngoài truyện, xem ăn mày ngoài đời thật có lập bang hay không. Nếu bạn mới ghé lần đầu thì bấm đăng ký kênh Võ Lâm Lăn Lóc giúp mình nhé. Trước khi leo, có ba luật của giang hồ cần nhớ. Luật thứ nhất, ở Cái Bang không ai nhìn mặt mà đoán bậc, người ta đếm túi. Đệ tử đeo túi vải trên lưng, ít nhất là không túi, nhiều nhất là chín túi. Túi càng nhiều, bậc càng cao.",
        "verbatim_outro": "Ông trao gậy, trao ghế rồi tiếp tục đi khắp thiên hạ tìm món ngon. Những năm cuối đời, trên đỉnh Hoa Sơn, ông gặp lại kẻ thù cả đời là Âu Dương Phong. Hai ông lão đấu với nhau tới kiệt sức rồi ôm nhau cười lớn mà chết. Giữa một ngọn núi đầy người leo lên và lăn xuống, người buông ghế sớm nhất lại là người ra đi nhẹ nhõm nhất. Còn bạn, nếu lạc vào cái bang, bạn chọn dừng ở bậc nào? Làm đệ tử ba túi ngồi đầu chợ nghe đủ chuyện thiên hạ hay leo lên chín túi để rồi lúc nào cũng phải canh chừng người đứng sau lưng? Bình luận cho mình biết nhé. Nếu t"
      },
      {
        "video_id": "07_GzQiuh0-2dg",
        "title": "Top 10 Ác Nhân Đáng Sợ Nhất Truyện Kim Dung",
        "duration_sec": 631.0,
        "word_count": 2462,
        "verbatim_hook": "phải có ác nhân, mà ác nhân của Kim Dung thì không phải dạng vừa đâu. Có kẻ giết người không chớp mắt, có kẻ cười hiền như ông Bụt nhưng sau lưng giấu dao. Hôm nay mình xếp hạng 10 ác nhân đáng sợ nhất truyện Kim Dung, đếm ngược từ hạng 10 lên hạng nhất. Tiêu chí là độ ác, độ lì và độ nguy hiểm khi lỡ đứng cạnh họ.",
        "verbatim_body_core": "Cái kết của hắn ở Miếu Thiết Thương. Hắn vung tay đánh Hoàng Dung nhưng trên người cô là bộ nhuyễn vị giáp đầy gai, mà gai lại dính sẵn nọc rắn của Âu Dương Phong. Đánh người mà tự trúng độc, Dương Khang chết ngay trong ngôi miếu ấy. Bầy quạ mổ xác hắn cũng lăn ra chết, ác tới mức quạ ăn cũng không tiêu. Hắn xếp cuối bảng vì ác kiểu ham vinh hoa, chưa tới mức tâm thần. Nhưng đứa con hắn để lại thì còn nổi tiếng hơn cả cha, đó là Dương Quá. Hạng chín là Lý Mạc Sầu, biệt hiệu Xích Luyện Tiên Tử trong Thần Điêu Hiệp Lữ. Cô là sư tỷ của Tiểu Long Nữ, xinh đẹp, mặc áo đạo cô, tay cầm phất trần, nhưng phía sau là Ngũ Độc Thần Chưởng và Băng Phách Ngân Châm, chạm vào là",
        "verbatim_outro": "Cuối cùng, lúc Nhạc Bất Quần định giết Lệnh Hồ Xung, Ni Cô Nghi Lâm, người hiền lành nhất truyện, cầm kiếm đâm từ phía sau. Ngụy quân tử chết dưới tay người chưa từng muốn ai. Nhìn lại cả danh sách, mình thấy một quy luật. Ác nhân Kim Dung hiếm khi sinh ra đã ác. Lý Mạc Sầu vì thất tình, Khang Mẫn vì một ánh mắt, Đoàn Diên Khánh vì mất ngai vàng, Mộ Dung Bác vì giấc mộng phục quốc, Nhạc Bất Quần vì sợ mất danh tiếng. Ai cũng bắt đầu từ một mong muốn rất con người, rồi để nó lớn dần tới mức nuốt mất chính mình. Còn bạn, bạn thấy ai mới xứng đáng"
      },
      {
        "video_id": "08_LcaLnSwWaME",
        "title": "Tóm Tắt Toàn Bộ Thiên Long Bát Bộ Trong 42 Phút",
        "duration_sec": 2569.0,
        "word_count": 10341,
        "verbatim_hook": "quân Tống và Liêu đang giương cung chờ lệnh, có một đại hán người Khiết Đan đứng một mình. Trong tay anh là hai nửa của một mũi tên vừa bị bẻ gãy. Mười vạn quân Liêu sau lưng gọi anh là đại vương, còn cả Võ Lâm Trung Nguyên trước mặt thì từng gọi anh là kẻ phản bội, tên giặc ngoại tộc, kẻ giết cha",
        "verbatim_body_core": "Rồi, vào chuyện luôn. Truyện bắt đầu ở nước Đại Lý, một vương quốc nhỏ ở phía Tây Nam thời Bắc Tống. Nhà vua Đại Lý là Bảo Định Đế Đoàn Chính Minh. Em trai ông là Trấn Nam Vương Đoàn Chính Thuần, võ công cao, đẹp trai và đa tình tới mức đi đâu cũng để lại một mối tình. Con trai của Đoàn Chính Thuần là thế tử Đoàn Dự, một cậu công tử thư sinh hiền lành. Cả nhà họ Đoàn đều là cao thủ võ lâm, riêng Đoàn Dự thì ghét võ, chỉ thích đọc kinh Phật, ngâm thơ và nói đạo lý không giết hại sinh linh. Bị cha ép học võ, Đoàn Dự bỏ nhà ra đi luôn. Đúng kiểu nổi loạn tuổi mới lớn, nhưng là nổi loạn một mình giữa giang hồ đầy đao kiếm mà trong người không có nổi một chiêu tự vệ.",
        "verbatim_outro": "Mộ Dung Phục mắc kẹt ở chữ Tham, Tiêu Viễn Sơn ở chữ Hận, Đoàn Dự ở chữ Si, A Tử ở chữ Yêu. Đúng như cái tên tám bộ chúng, ai cũng có thần thông nhưng không ai thoát được khổ. Nếu thấy hay thì cho mình một like và bình luận xem trong ba anh em Tiêu Phong, Hư Trúc, Đoàn Dự, bạn thích ai nhất nhá. Còn mình thì vẫn nghĩ mãi về người Đại Hán đứng giữa hai đội quân ở Nhạn Môn Quan. Cả đời anh bị hỏi một câu, anh là người Hán hay người Khiết Đan? Đến cuối cùng anh trả lời bằng cả mạng sống rằng anh chỉ là một người không muốn thấy thêm ai phải chết v"
      }
    ],
    "ai_character_bible": {}
  },
  "forensic_evidence_summary": {
    "samples_analyzed": 1,
    "total_minutes_analyzed": 0.67,
    "total_words_mined": 58777
  }
}
```
