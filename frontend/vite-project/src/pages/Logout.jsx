import React from "react";
import { useNavigate } from "react-router-dom";

function Logout() {
  const navigate = useNavigate();

  const handleLogin = () => {
    navigate("/login");
  };

  return (
    <div
      className="min-h-screen bg-cover bg-center bg-no-repeat flex items-center justify-center"
      style={{
        backgroundImage: "url('/logout.png')",
      }}
    >
      {/* Dark cinematic overlay */}
      <div className="absolute inset-0 bg-black/20"></div>

      {/* Login Again button */}
      <div className="absolute bottom-45 left-0 right-0 flex justify-center overflow-hidden">
       <button
          onClick={handleLogin}
          className="hover:scale-110 transition-transform duration-300 "
        >
          <img
            src="/login_again.png"
            alt="Login Again"
            className="w-50 h-auto  object-contain"
          />
        </button>
      </div>
    </div>
  );
}

export default Logout;