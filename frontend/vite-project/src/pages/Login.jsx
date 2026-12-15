import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  const navigate = useNavigate();

  const handleLogin = async (e) => {
    e.preventDefault();
    setMessage("");

    try {
      const response = await api.post("/auth/login", {
        email,
        password,
      });

      const user = response.data.user;

      localStorage.setItem("user", JSON.stringify(user));

      if (user.role === "admin") {
        navigate("/admin");
      } else if (user.role === "donor") {
        navigate("/donor");
      } else if (user.role === "recipient") {
        navigate("/recipient");
      }
    } catch (error) {
      if (error.response) {
        setMessage(error.response.data.message);
      } else {
        setMessage("Unable to connect to the server.");
      }
    }
  };

  return (
    <div
      className="min-h-screen bg-cover bg-center flex items-center justify-center px-4"
      style={{ backgroundImage: "url('/login.png')" }}
    >
    <img
      src="logo.png"
      alt="REIVA Blood Management"
      className="absolute top-2 -left-8 w-42 md:w-50"
    />

        <div className="w-full max-w-md bg-white/20 backdrop-blur-md border-2 border-white rounded-2xl shadow-2xl p-8">
        <h1 className="text-3xl font-bold text-gray-800 text-center mb-2">
          Welcome Back
        </h1>

        <p className="text-gray-500 text-center mb-8">
          Login to your Blood Bank account
        </p>

        <form onSubmit={handleLogin} className="space-y-5">

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Email
            </label>

            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg
                         focus:outline-none focus:ring-2 focus:ring-red-500
                         focus:border-transparent"
              required
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Password
            </label>

            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="Enter your password"
              className="w-full px-4 py-3 border border-gray-300 rounded-lg
                         focus:outline-none focus:ring-2 focus:ring-red-500
                         focus:border-transparent"
              required
            />
          </div>

          {message && (
            <div className="bg-red-50 text-red-600 border border-red-200 rounded-lg p-3 text-sm">
              {message}
            </div>
          )}

          <button
            type="submit"
            className="w-full bg-[#de2929] hover:bg-[#700000] active:scale-95
                     text-white font-semibold py-3 rounded-lg
                      transition-all duration-50 shadow-md"
        >
            Login
        </button>

        </form>

        <p className="text-center text-gray-500 text-sm mt-6">
          Don't have an account? {" "}
          <button
            type="button"
            onClick={() => navigate("/register")}
            className="text-red-600  ml-2 inline-block font-semibold hover:scale-110 transition-transform duration-200"
          >
             Register
          </button>
        </p>

      </div>
    </div>
  );
}

export default Login;