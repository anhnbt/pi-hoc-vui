import { useEffect, useState } from 'react';

export type Trang = 'bo-me' | 'con' | 'bo';

function doc(): { trang: Trang; tinhHuong: string | null } {
  const hash = window.location.hash.replace(/^#/, '');
  const [duongDan, query = ''] = hash.split('?');
  const tinhHuong = new URLSearchParams(query).get('tinh-huong');
  const ten = duongDan.replace(/^\/+/, '').replace(/\/+$/, '');
  const trang: Trang = ten === 'con' ? 'con' : ten === 'bo' ? 'bo' : 'bo-me';
  return { trang, tinhHuong };
}

export function useHashRoute(): { trang: Trang; tinhHuong: string | null } {
  const [route, setRoute] = useState(doc);
  useEffect(() => {
    const capNhat = () => setRoute(doc());
    window.addEventListener('hashchange', capNhat);
    return () => window.removeEventListener('hashchange', capNhat);
  }, []);
  return route;
}
