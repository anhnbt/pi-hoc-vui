import type { ParentScenario } from '../types';

export const PARENT_SCENARIOS: ParentScenario[] = [
  {
    id: 'avoidance',
    label: 'Con kêu khó / Nhất quyết không ngồi vào bàn',
    icon: 'Hand',
    validationScript:
      'Bố hiểu bài này nhìn nhiều chữ nên con thấy ngán. Không sao cả, tạm thời mình chưa cầm bút viết vội đâu, ngồi cùng bố 1 phút xem thử thôi nhé.',
    externalizationScript:
      'Con nhìn xem, bài văn 4 câu này giống như một con trùm to, mình đừng đánh cả con một lúc. Bố với con lập đội, chia nó thành 4 miếng nhỏ xíu để xử từng miếng nhé!',
    diagnosticOptions: {
      question: 'Bố hỏi con: "Bây giờ điều gì làm con thấy ngại nhất?"',
      choices: [
        {
          key: 'A',
          text: 'Con đọc đề chưa hiểu phải viết về cái gì.',
          microAction:
            'Bố giải thích đề bằng một ví dụ thật quen ở ngay trước mặt (như chiếc bút hay cái cặp của con) trong 30 giây, rồi hỏi con chọn tả món nào.',
        },
        {
          key: 'B',
          text: 'Con nghĩ không ra ý, không biết bắt đầu câu đầu tiên sao.',
          microAction:
            'Xếp một bài "Viết đoạn văn" vào hàng bài trên bàn học của con, cho con đọc câu hỏi gợi ý Câu 1 và bấm chọn 1–2 thẻ màu có sẵn thay vì bắt con tự nghĩ từ đầu.',
        },
        {
          key: 'C',
          text: 'Con ngại phải viết nhiều dòng mỏi tay.',
          microAction:
            'Thoả thuận nhanh: con chỉ cần nói miệng và bấm ghép chữ trên màn hình cho xong 4 câu trước, bố ghi giúp hoặc chụp lại rồi con chép 2 câu đầu, nghỉ uống nước mới chép nốt 2 câu sau.',
        },
      ],
    },
    dontSay: [
      'Bài dễ ợt thế này mà cũng kêu khó à?',
      'Bạn A, bạn B lớp con viết xong lâu rồi đấy!',
      'Ngồi vào bàn ngay không bố tắt TV / thu đồ chơi bây giờ!',
      'Tại sao lúc nào đến giờ học con cũng lề mề thế?',
    ],
  },
  {
    id: 'perfectionism',
    label: 'Con làm rất chậm / Tẩy xóa liên tục vì sợ sai',
    icon: 'Eraser',
    validationScript:
      'Bố thấy con rất muốn chữ đẹp và câu văn thật hay, nên con mới cẩn thận như vậy. Nhưng cứ tẩy hoài là tay mỏi và giấy rách mất, thương lắm.',
    externalizationScript:
      'Cái cục tẩy đang rủ con chơi trò xóa chữ cho hết giờ đấy! Mình cất tạm cục tẩy sang một bên 3 phút nhé, coi như đang viết bản nháp bí mật, sai đâu bố con mình chỉnh sau.',
    diagnosticOptions: {
      question: 'Bố hỏi nhỏ: "Con đang sợ nhất điều gì nếu lỡ viết chưa đúng?"',
      choices: [
        {
          key: 'A',
          text: 'Con sợ sai chính tả hoặc dùng từ bị cô phê bình.',
          microAction:
            'Xếp một bài "Viết đoạn văn" vào hàng bài để con lắp nháp trên máy ở bàn học trước. Trên màn hình xóa sửa không tốn sức, kiểm tra đủ ý và đúng chữ xong mới chép 1 lần sạch đẹp vào vở.',
        },
        {
          key: 'B',
          text: 'Con sợ chữ xấu, lệch dòng ô li.',
          microAction:
            'Bố đặt ngón tay giữ nhẹ mép vở, khen ngay 1 chữ cái con viết tròn nhất trong dòng vừa rồi, và nhắc: "Chữ rõ đọc được là đạt 10 điểm cố gắng rồi".',
        },
        {
          key: 'C',
          text: 'Con muốn viết câu thật dài cho hay nhưng lại bị rối ý.',
          microAction:
            'Rút gọn quy tắc xuống đúng 1 mẫu câu ngắn lớp 2 (Ai là gì? / Ai làm gì?). Câu ngắn mà đủ chủ ngữ, vị ngữ luôn hay hơn câu dài bị lủng củng.',
        },
      ],
    },
    dontSay: [
      'Lại tẩy nữa à? Rách hết quyển vở bây giờ!',
      'Sao con viết chậm như rùa thế, có mỗi một câu mà mất 15 phút?',
      'Chữ xấu thế này thì viết lại từ đầu đi.',
      'Tại sao bố nhắc mãi mà con vẫn quên dấu?',
    ],
  },
  {
    id: 'overwhelmed',
    label: 'Con ngẩn ngơ / Dễ tủi thân, rơm rớm nước mắt',
    icon: 'CloudRain',
    validationScript:
      'Ồ, bố thấy mắt con hơi rơm rớm rồi. Chắc nãy giờ đầu óc con đang mệt và rối quá đúng không? Lại đây bố ôm một cái hoặc uống ngụm nước mát đã, không cần vội đâu.',
    externalizationScript:
      'Cơn "bối rối" vừa ập tới làm đầu mình hơi tắc nghẽn chút thôi, không phải tại con dốt đâu. Đợi 30 giây cho cơn bối rối trôi qua, bố với con làm từng câu siêu ngắn nhé.',
    diagnosticOptions: {
      question: 'Sau khi con dịu lại, bố hỏi nhẹ: "Bố giúp con phần nào bây giờ?"',
      choices: [
        {
          key: 'A',
          text: 'Con vừa bị bố nhắc nhiều nên thấy tủi thân, sợ bị mắng.',
          microAction:
            'Hạ giọng thật nhỏ và chậm lại. Bố nhận phần lỗi nhẹ nhàng: "Xin lỗi con lúc nãy bố nói hơi to làm con giật mình. Giờ bố ngồi cạnh cổ vũ con thôi nhé".',
        },
        {
          key: 'B',
          text: 'Con thấy đầu óc trống rỗng, nhìn câu hỏi mà không hiểu gì.',
          microAction:
            'Đóng vở lại 1 phút, chuyển sang trò nói miệng vui: bố hỏi 1 câu thật dễ ("Cái cặp của con màu gì?"), con trả lời 2–3 từ là bố khen và ghi nhận ngay.',
        },
        {
          key: 'C',
          text: 'Con mệt hoặc buồn ngủ sau cả ngày đi học ở trường.',
          microAction:
            'Cho con đứng dậy vươn vai, uống nước trong 2 phút. Chỉ làm đúng 2 câu ngắn trong bài "Viết đoạn văn" trên bàn học hôm nay, phần chép vở để sáng mai hoặc sau khi nghỉ ngơi.',
        },
      ],
    },
    dontSay: [
      'Có việc học thôi mà cũng khóc nhè à?',
      'Lớn lớp 2 rồi, đừng có hơi tí là mếu máo như em bé!',
      'Nhìn mặt ngẩn ngơ ra thế kia thì làm sao mà nhớ bài được?',
      'Thôi khóc đi rồi ngồi làm tiếp, không ai dỗ đâu.',
    ],
  },
  // NHÁP: bố duyệt
  {
    id: 'distracted',
    label: 'Con ngồi nhưng nghịch / Lơ đễnh',
    icon: 'Shapes',
    validationScript:
      'Bố thấy con vẫn ngồi vào bàn đúng giờ, thế là giỏi rồi. Ngồi lâu thì tay chân cứ muốn đi chơi một chút, ai cũng vậy, bố cũng thế mà.',
    externalizationScript:
      'Hình như anh Nghịch vừa lẻn lên bàn rủ con chơi rồi! Anh ấy hay rủ đúng lúc mình đang làm dở đấy. Bố với con mời anh Nghịch ra ngồi chờ ở góc bàn, mình làm xong phần này rồi cho anh ấy chơi cùng 1 phút nhé.',
    diagnosticOptions: {
      question: 'Bố hỏi nhẹ: "Anh Nghịch đang rủ con làm gì thế?"',
      choices: [
        {
          key: 'A',
          text: 'Trên bàn có đồ chơi, cục tẩy, cái bút hay quá nên con cứ cầm lên nghịch.',
          microAction:
            'Bố với con dọn bàn trong 30 giây: chỉ để lại vở, sách đang làm và đúng 1 cây bút. Đồ chơi và đồ thừa cho vào "hộp chờ của anh Nghịch", làm xong bài này con được mở hộp.',
        },
        {
          key: 'B',
          text: 'Bài dài quá, con không biết làm đến bao giờ mới xong.',
          microAction:
            'Bố lấy bút chì khoanh đúng 1 phần nhỏ (một phép tính hoặc 2 dòng) và nói: "Mình chỉ làm đến đây thôi." Con làm xong phần khoanh thì bố đánh một dấu tích thật to, rồi mới khoanh phần tiếp theo.',
        },
        {
          key: 'C',
          text: 'Con ngồi lâu rồi, người cứ ngọ nguậy, muốn đứng dậy.',
          microAction:
            'Cho con đứng dậy nhảy bật tại chỗ 5 cái hoặc vươn vai thật cao rồi uống ngụm nước, hết 1 phút. Ngồi lại, bố hỏi: "Vòng tròn đồng hồ của bài này còn mấy phút nhỉ?" để con tự nhìn và bắt đầu lại.',
        },
      ],
    },
    dontSay: [
      'Ngồi im! Con có tập trung vào không hả?',
      'Ngồi cả buổi mà chưa xong nổi một bài là sao?',
      'Cầm đồ chơi lần nữa là bố vứt đi đấy!',
      'Bạn A tối nào cũng ngồi học ngoan, sao con không được như thế?',
    ],
  },
];
