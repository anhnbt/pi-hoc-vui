import { useEffect } from 'react';
import { guiXuongCu } from './api/banHoc';
import { useHashRoute } from './hooks/useHashRoute';
import { layVaXoaTienDoCu } from './utils/storage';
import { ParentPage } from './pages/ParentPage';
import { StudentDeskPage } from './pages/StudentDeskPage';
import { DadDeskPage } from './pages/DadDeskPage';

export function App() {
  const { trang } = useHashRoute();

  useEffect(() => {
    const cu = layVaXoaTienDoCu();
    if (cu) {
      guiXuongCu(cu).catch(() => {
        // Gửi không được: trả lại khoá để lần sau thử lại.
        try {
          window.localStorage.setItem('tv2_workshop_progress_v1', JSON.stringify(cu));
        } catch {
          /* bỏ qua */
        }
      });
    }
  }, []);

  if (trang === 'con') return <StudentDeskPage />;
  if (trang === 'bo') return <DadDeskPage />;
  return <ParentPage />;
}

export default App;
