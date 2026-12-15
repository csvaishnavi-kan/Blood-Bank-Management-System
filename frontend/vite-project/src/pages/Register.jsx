import { useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";

function Register() {
  const navigate = useNavigate();

  const [role, setRole] = useState("donor");

  const [formData, setFormData] = useState({
    username: "",
    email: "",
    password: "",

    name: "",
    age: "",
    gender: "",
    blood_group: "",
    phone: "",
    address: "",
    date_of_birth: "",

    emergency_contact: "",
    communication_preferences: "",

    termsAccepted: false,
  });

  const [message, setMessage] = useState("");
  const [error, setError] = useState("");

  const handleChange = (e) => {
    const { name, value, type, checked } = e.target;

    setFormData({
      ...formData,
      [name]: type === "checkbox" ? checked : value,
    });
  };

  const handleRoleChange = (selectedRole) => {
    setRole(selectedRole);

    setFormData({
      ...formData,
      termsAccepted: false,
    });

    setMessage("");
    setError("");
  };

  const handleRegister = async (e) => {
    e.preventDefault();

    setMessage("");
    setError("");

    // --------------------------------
    // 1. Terms & Conditions validation
    // --------------------------------

    if (!formData.termsAccepted) {
      setError(
        `Please accept the ${role} Terms & Conditions before registering.`
      );
      return;
    }

    try {
      // --------------------------------
      // 2. Create User
      // --------------------------------

      const registerResponse = await api.post("/auth/register", {
        username: formData.username,
        email: formData.email,
        password: formData.password,
        role: role,
      });

      const userId = registerResponse.data.user_id;

      // --------------------------------
      // 3. Login automatically
      // --------------------------------

      const loginResponse = await api.post("/auth/login", {
        email: formData.email,
        password: formData.password,
      });

      const user = loginResponse.data.user;

      localStorage.setItem("user", JSON.stringify(user));

      // --------------------------------
      // 4. Create Donor Profile
      // --------------------------------

      if (role === "donor") {
          console.log("DONOR API CALLED");

        await api.post("/donors/", {
          user_id: userId,
          name: formData.name,
          age: Number(formData.age),
          gender: formData.gender,
          blood_group: formData.blood_group,
          phone: formData.phone,
          address: formData.address,
          date_of_birth: formData.date_of_birth || null,
          emergency_contact: formData.emergency_contact || null,
          communication_preferences:
            formData.communication_preferences || null,
        });

        setMessage("Donor registration completed successfully!");

        setTimeout(() => {
          navigate("/donor");
        }, 1000);
      }

      // --------------------------------
      // 5. Create Recipient Profile
      // --------------------------------

      if (role === "recipient") {
        await api.post("/recipients/", {
          user_id: userId,
          name: formData.name,
          age: Number(formData.age),
          gender: formData.gender,
          blood_group: formData.blood_group,
          phone: formData.phone,
          address: formData.address,
          date_of_birth: formData.date_of_birth || null,
        });

        setMessage("Recipient registration completed successfully!");

        setTimeout(() => {
          navigate("/recipient");
        }, 1000);
      }

    } catch (error) {
      console.error(error);

      if (error.response) {
        setError(error.response.data.message);
      } else {
        setError("Unable to connect to the server.");
      }
    }
  };

  return (
    <div
      className="relative min-h-screen bg-cover bg-center flex items-center justify-center px-4 md:px-10 py-10"
      style={{ backgroundImage: "url('/register.png')" }}
    >

      {/* REIVA Logo */}
      <img
        src="/logo.png"
        alt="REIVA Blood Management"
        className="absolute top-1 -left-8 w-38 md:w-47"
      />

      {/* Registration Card */}
      <div
          className="w-full max-w-5xl
             bg-white/20 backdrop-blur-md
             border-2 border-white
             rounded-2xl
             shadow-[0_10px_30px_rgba(0,0,0,0.6)]
             p-6 md:p-7
             mt-20"
      >

        {/* Heading */}
        <h1 className="text-3xl font-bold text-black text-center mb-6">
          Create Account
        </h1>

        {/* Role Selection */}
        <div className="mb-6">

          <p className="text-lg font-semibold text-black mb-3">
            Register As
          </p>

          <div className="flex gap-4">

            <button
              type="button"
              onClick={() => handleRoleChange("donor")}
              className={`flex-1 py-3 rounded-lg font-semibold
                         border-2 transition-all
                         ${
                           role === "donor"
                             ? "bg-[#8B0000] text-white border-[#8B0000]"
                             : "bg-white/60 text-black border-white hover:bg-white/80"
                         }`}
            >
              Donor
            </button>

            <button
              type="button"
              onClick={() => handleRoleChange("recipient")}
              className={`flex-1 py-3 rounded-lg font-semibold
                         border-2 transition-all
                         ${
                           role === "recipient"
                             ? "bg-[#8B0000] text-white border-[#8B0000]"
                             : "bg-white/60 text-black border-white hover:bg-white/80"
                         }`}
            >
              Recipient
            </button>

          </div>
        </div>

        <form onSubmit={handleRegister} className="space-y-4">

          {/* Username */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Username
            </label>

            <input
              type="text"
              name="username"
              value={formData.username}
              onChange={handleChange}
              placeholder="Enter username"
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Email */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Email
            </label>

            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="Enter email"
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Password */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Password
            </label>

            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter password"
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Full Name */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Full Name
            </label>

            <input
              type="text"
              name="name"
              value={formData.name}
              onChange={handleChange}
              placeholder="Enter full name"
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Age + Gender */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">

            <div>
              <label className="block text-sm font-semibold text-black mb-1">
                Age
              </label>

              <input
                type="number"
                name="age"
                value={formData.age}
                onChange={handleChange}
                placeholder="Enter age"
                min="1"
                className="w-full px-4 py-3 bg-white/80 border border-gray-300
                           rounded-lg focus:outline-none focus:ring-2
                           focus:ring-[#8B0000]"
                required
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-black mb-1">
                Gender
              </label>

              <select
                name="gender"
                value={formData.gender}
                onChange={handleChange}
                className="w-full px-4 py-3 bg-white/80 border border-gray-300
                           rounded-lg focus:outline-none focus:ring-2
                           focus:ring-[#8B0000]"
                required
              >
                <option value="">Select gender</option>
                <option value="Female">Female</option>
                <option value="Male">Male</option>
                <option value="Other">Other</option>
              </select>
            </div>

          </div>

          {/* Blood Group */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Blood Group
            </label>

            <select
              name="blood_group"
              value={formData.blood_group}
              onChange={handleChange}
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            >
              <option value="">Select blood group</option>
              <option value="A+">A+</option>
              <option value="A-">A-</option>
              <option value="B+">B+</option>
              <option value="B-">B-</option>
              <option value="AB+">AB+</option>
              <option value="AB-">AB-</option>
              <option value="O+">O+</option>
              <option value="O-">O-</option>
            </select>
          </div>

          {/* Phone */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Phone Number
            </label>

            <input
              type="tel"
              name="phone"
              value={formData.phone}
              onChange={handleChange}
              placeholder="Enter 10-digit phone number"
              maxLength="10"
              pattern="[0-9]{10}"
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Address */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Address
            </label>

            <textarea
              name="address"
              value={formData.address}
              onChange={handleChange}
              placeholder="Enter address"
              rows="2"
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Date of Birth */}
          <div>
            <label className="block text-sm font-semibold text-black mb-1">
              Date of Birth
            </label>

            <input
              type="date"
              name="date_of_birth"
              value={formData.date_of_birth}
              onChange={handleChange}
              className="w-full px-4 py-3 bg-white/80 border border-gray-300
                         rounded-lg focus:outline-none focus:ring-2
                         focus:ring-[#8B0000]"
              required
            />
          </div>

          {/* Donor-specific fields */}
          {role === "donor" && (
            <>
              <div>
                <label className="block text-sm font-semibold text-black mb-1">
                  Emergency Contact
                </label>

                <input
                  type="tel"
                  name="emergency_contact"
                  value={formData.emergency_contact}
                  onChange={handleChange}
                  placeholder="Enter emergency contact"
                  maxLength="10"
                  pattern="[0-9]{10}"
                  className="w-full px-4 py-3 bg-white/80 border border-gray-300
                             rounded-lg focus:outline-none focus:ring-2
                             focus:ring-[#8B0000]"
                  required
                />
              </div>

              <div>
                <label className="block text-sm font-semibold text-black mb-1">
                  Communication Preference
                </label>

                <select
                  name="communication_preferences"
                  value={formData.communication_preferences}
                  onChange={handleChange}
                  className="w-full px-4 py-3 bg-white/80 border border-gray-300
                             rounded-lg focus:outline-none focus:ring-2
                             focus:ring-[#8B0000]"
                  required
                >
                  <option value="">Select preference</option>
                  <option value="Email">Email</option>
                  <option value="Phone">Phone</option>
                  <option value="SMS">SMS</option>
                  <option value="Email and Phone">
                    Email and Phone
                  </option>
                </select>
              </div>
            </>
          )}

          {/* Terms and Conditions */}
          <div className="bg-white/50 border border-white rounded-lg p-4 mt-5">

            <h2 className="text-lg font-bold text-black mb-3">
              {role === "donor"
                ? "Donor Terms & Conditions"
                : "Recipient Terms & Conditions"}
            </h2>

            <p className="text-sm text-gray-800 leading-6">
              {role === "donor"
                ? "By completing this registration, you certify that you are in good general health, meet the mandatory age and weight thresholds, and have provided a fully accurate and comprehensive medical and travel history. You hereby grant consent for a standard pre-donation physical screening and authorize the blood bank to perform mandatory infectious disease testing on your donation. You acknowledge that your blood donation is entirely voluntary and non-remunerated, and you agree to adhere strictly to all post-donation medical and safety instructions provided by the attending healthcare staff."
                : "By executing this document, you formally request and authorize the designated healthcare team to administer the prescribed blood or blood components. You acknowledge that your attending physician has explained the clinical necessity, expected benefits, inherent risks, and available alternatives of this procedure. You recognize that despite rigorous testing and screening protocols, the transmission of infectious agents or adverse biological reactions remains an inherent risk. You consent to the collection of necessary blood samples for cross-matching and compatibility testing, and you agree to comply with all clinical monitoring requirements during and after the transfusion."}
            </p>

            <label className="flex items-start gap-3 mt-4 cursor-pointer">

              <input
                type="checkbox"
                name="termsAccepted"
                checked={formData.termsAccepted}
                onChange={handleChange}
                className="mt-1 w-5 h-5 accent-[#8B0000]"
              />

              <span className="text-sm font-semibold text-black">
                I have read and agree to the above Terms & Conditions.
              </span>

            </label>

          </div>

          {/* Error */}
          {error && (
            <div className="bg-red-50 text-red-700 border border-red-300
                            rounded-lg p-3 text-center text-sm">
              {error}
            </div>
          )}

          {/* Success */}
          {message && (
            <div className="bg-green-50 text-green-700 border border-green-300
                            rounded-lg p-3 text-center text-sm">
              {message}
            </div>
          )}

          {/* Register Button */}
          <button
            type="submit"
            className="w-full bg-[#c70f0f] hover:bg-[#700000]
                       active:scale-95 text-white font-semibold
                       py-3 rounded-lg transition-all duration-150
                       shadow-md"
          >
            Register
          </button>

        </form>

        {/* Login */}
        <p className="text-center text-gray-700 mt-6">
          Already have an account?

          <button
            type="button"
            onClick={() => navigate("/login")}
            className="text-red-600 ml-2 inline-block font-semibold
                       hover:scale-110 transition-transform duration-200"
          >
            Login
          </button>
        </p>

      </div>
    </div>
  );
}

export default Register;