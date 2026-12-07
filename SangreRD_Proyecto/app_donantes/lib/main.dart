import 'package:flutter/material.dart';
import 'package:http/http.dart' as http;
import 'dart:convert';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:intl/intl.dart'; // Para formatear fechas

void main() {
  runApp(const MiApp());
}

class MiApp extends StatelessWidget {
  const MiApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      title: 'SangreRD Donantes',
      debugShowCheckedModeBanner: false,
      theme: ThemeData(
        primaryColor: const Color(0xFFD32F2F),
        scaffoldBackgroundColor: const Color(0xFFFAF8F5),
        textTheme: GoogleFonts.interTextTheme(),
      ),
      home: const PantallaLogin(),
    );
  }
}

// ==========================================
// LOGIN (Se mantiene igual)
// ==========================================
class PantallaLogin extends StatefulWidget {
  const PantallaLogin({super.key});
  @override
  State<PantallaLogin> createState() => _PantallaLoginState();
}

class _PantallaLoginState extends State<PantallaLogin> {
  final TextEditingController _correoController = TextEditingController();
  final TextEditingController _contrasenaController = TextEditingController();
  bool _cargando = false;
  String _error = '';
  final String apiUrl = "http://127.0.0.1:8000"; 

  Future<void> iniciarSesion() async {
    setState(() { _cargando = true; _error = ''; });
    try {
      final respuesta = await http.post(
        Uri.parse('$apiUrl/api/login'),
        headers: {'Content-Type': 'application/json'},
        body: jsonEncode({'correo': _correoController.text, 'contrasena': _contrasenaController.text}),
      );
      if (respuesta.statusCode == 200) {
        final datos = jsonDecode(respuesta.body);
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('token_sangrerd', datos['token_acceso']);
        if (!mounted) return;
        Navigator.pushReplacement(context, MaterialPageRoute(builder: (context) => const PantallaPrincipal()));
      } else {
        setState(() { _error = 'Correo o contraseña incorrectos.'; });
      }
    } catch (e) {
      setState(() { _error = 'Error de conexión. ¿Backend encendido?'; });
    } finally {
      setState(() { _cargando = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(24.0),
            child: Column(
              mainAxisAlignment: MainAxisAlignment.center,
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                const Icon(Icons.water_drop, size: 80, color: Color(0xFFD32F2F)),
                const SizedBox(height: 20),
                const Text('SangreRD', textAlign: TextAlign.center, style: TextStyle(fontSize: 32, fontWeight: FontWeight.bold, color: Color(0xFFD32F2F))),
                const SizedBox(height: 10),
                const Text('Portal de Donantes', textAlign: TextAlign.center, style: TextStyle(fontSize: 16, color: Colors.grey)),
                const SizedBox(height: 40),
                if (_error.isNotEmpty)
                  Container(
                    padding: const EdgeInsets.all(10), margin: const EdgeInsets.only(bottom: 20),
                    decoration: BoxDecoration(color: Colors.red.shade50, borderRadius: BorderRadius.circular(8)),
                    child: Text(_error, style: TextStyle(color: Colors.red.shade900), textAlign: TextAlign.center),
                  ),
                TextField(
                  controller: _correoController,
                  decoration: InputDecoration(labelText: 'Correo Electrónico', prefixIcon: const Icon(Icons.email), border: OutlineInputBorder(borderRadius: BorderRadius.circular(12))),
                  keyboardType: TextInputType.emailAddress,
                ),
                const SizedBox(height: 20),
                TextField(
                  controller: _contrasenaController, obscureText: true,
                  decoration: InputDecoration(labelText: 'Contraseña', prefixIcon: const Icon(Icons.lock), border: OutlineInputBorder(borderRadius: BorderRadius.circular(12))),
                ),
                const SizedBox(height: 30),
                ElevatedButton(
                  onPressed: _cargando ? null : iniciarSesion,
                  style: ElevatedButton.styleFrom(backgroundColor: const Color(0xFFD32F2F), foregroundColor: Colors.white, padding: const EdgeInsets.symmetric(vertical: 16), shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(12))),
                  child: _cargando ? const CircularProgressIndicator(color: Colors.white) : const Text('Iniciar Sesión', style: TextStyle(fontSize: 16, fontWeight: FontWeight.bold)),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}

// ==========================================
// PANTALLA PRINCIPAL CON TABS
// ==========================================
class PantallaPrincipal extends StatefulWidget {
  const PantallaPrincipal({super.key});
  @override
  State<PantallaPrincipal> createState() => _PantallaPrincipalState();
}

class _PantallaPrincipalState extends State<PantallaPrincipal> {
  int _indiceActual = 0;

  // Aquí definimos las pantallas que irán en las pestañas
  final List<Widget> _pantallas = [
    const PantallaPerfil(),       // Pestaña 0
    const PantallaTrazabilidad(), // Pestaña 1
  ];

  void cerrarSesion() async {
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token_sangrerd');
    if (!mounted) return;
    Navigator.pushReplacement(context, MaterialPageRoute(builder: (context) => const PantallaLogin()));
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: _pantallas[_indiceActual],
      bottomNavigationBar: BottomNavigationBar(
        currentIndex: _indiceActual,
        onTap: (index) {
          setState(() { _indiceActual = index; });
        },
        selectedItemColor: const Color(0xFFD32F2F),
        unselectedItemColor: Colors.grey,
        items: const [
          BottomNavigationBarItem(icon: Icon(Icons.person), label: 'Mi Perfil'),
          BottomNavigationBarItem(icon: Icon(Icons.timeline), label: 'Trazabilidad'),
        ],
      ),
    );
  }
}

// ==========================================
// PESTAÑA 1: PERFIL DEL DONANTE
// ==========================================
class PantallaPerfil extends StatefulWidget {
  const PantallaPerfil({super.key});
  @override
  State<PantallaPerfil> createState() => _PantallaPerfilState();
}

class _PantallaPerfilState extends State<PantallaPerfil> {
  final String apiUrl = "http://127.0.0.1:8000";
  Map<String, dynamic>? perfilDonante;
  bool _cargando = true;

  @override
  void initState() {
    super.initState();
    cargarPerfil();
  }

  Future<void> cargarPerfil() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token_sangrerd');
    if (token == null) return;

    try {
      final respuesta = await http.get(
        Uri.parse('$apiUrl/api/mi-perfil-donante'),
        headers: {'Authorization': 'Bearer $token'},
      );
      if (respuesta.statusCode == 200) {
        setState(() { perfilDonante = jsonDecode(respuesta.body); _cargando = false; });
      }
    } catch (e) {
      setState(() { _cargando = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_cargando) return const Center(child: CircularProgressIndicator());
    if (perfilDonante == null) return const Center(child: Text('Error al cargar perfil'));

    return Scaffold(
      appBar: AppBar(title: const Text('Mi Perfil'), backgroundColor: const Color(0xFFD32F2F), foregroundColor: Colors.white),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(24.0),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            Container(
              padding: const EdgeInsets.all(30),
              decoration: BoxDecoration(
                gradient: const LinearGradient(colors: [Color(0xFFD32F2F), Color(0xFFB71C1C)]),
                borderRadius: BorderRadius.circular(20),
                boxShadow: [BoxShadow(color: Colors.red.withOpacity(0.4), blurRadius: 15, offset: const Offset(0, 5))],
              ),
              child: Column(
                children: [
                  const Text('Bienvenido,', style: TextStyle(color: Colors.white70, fontSize: 16)),
                  Text(perfilDonante!['nombre'], textAlign: TextAlign.center, style: const TextStyle(color: Colors.white, fontSize: 24, fontWeight: FontWeight.bold)),
                  const SizedBox(height: 20),
                  const Text('Tu tipo de sangre', style: TextStyle(color: Colors.white70, fontSize: 14)),
                  Text(perfilDonante!['tipo_sangre'], style: const TextStyle(color: Colors.white, fontSize: 60, fontWeight: FontWeight.bold)),
                ],
              ),
            ),
            const SizedBox(height: 30),
            Card(
              shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
              child: ListTile(
                leading: const Icon(Icons.check_circle, color: Colors.green, size: 40),
                title: const Text('Estado de Elegibilidad', style: TextStyle(fontWeight: FontWeight.bold)),
                subtitle: Text(perfilDonante!['estado']),
              ),
            ),
          ],
        ),
      ),
    );
  }
}

// ==========================================
// PESTAÑA 2: TRAZABILIDAD
// ==========================================
class PantallaTrazabilidad extends StatefulWidget {
  const PantallaTrazabilidad({super.key});
  @override
  State<PantallaTrazabilidad> createState() => _PantallaTrazabilidadState();
}

class _PantallaTrazabilidadState extends State<PantallaTrazabilidad> {
  final String apiUrl = "http://127.0.0.1:8000";
  List<dynamic> donaciones = [];
  bool _cargando = true;

  @override
  void initState() {
    super.initState();
    cargarTrazabilidad();
  }

  Future<void> cargarTrazabilidad() async {
    final prefs = await SharedPreferences.getInstance();
    final token = prefs.getString('token_sangrerd');
    
    try {
      final respuesta = await http.get(
        Uri.parse('$apiUrl/api/mis-trazabilidades'),
        headers: {'Authorization': 'Bearer $token'},
      );
      if (respuesta.statusCode == 200) {
        setState(() { donaciones = jsonDecode(respuesta.body); _cargando = false; });
      }
    } catch (e) {
      setState(() { _cargando = false; });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('Trazabilidad'), backgroundColor: const Color(0xFFD32F2F), foregroundColor: Colors.white),
      body: _cargando
          ? const Center(child: CircularProgressIndicator())
          : donaciones.isEmpty
              ? const Center(child: Text('Aún no tienes donaciones registradas.'))
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: donaciones.length,
                  itemBuilder: (context, index) {
                    final donacion = donaciones[index];
                    final fechaExt = DateTime.parse(donacion['fecha_extraccion']);
                    
                    return Card(
                      margin: const EdgeInsets.only(bottom: 20),
                      shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(15)),
                      child: Padding(
                        padding: const EdgeInsets.all(16.0),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Row(
                              mainAxisAlignment: MainAxisAlignment.spaceBetween,
                              children: [
                                Text('Bolsa: ${donacion['codigo_bolsa']}', style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 16)),
                                Chip(
                                  label: Text(donacion['estado'], style: const TextStyle(color: Colors.white, fontSize: 12)),
                                  backgroundColor: Colors.green,
                                ),
                              ],
                            ),
                            Text('Componente: ${donacion['componente']}'),
                            Text('Extracción: ${DateFormat('dd/MM/yyyy').format(fechaExt)}'),
                            const Divider(height: 30),
                            const Text('Línea de Tiempo:', style: TextStyle(fontWeight: FontWeight.bold)),
                            const SizedBox(height: 10),
                            
                            // Aquí dibujamos la línea de tiempo
                            ...donacion['eventos'].map<Widget>((evento) {
                              final fechaEv = DateTime.parse(evento['fecha']);
                              return Padding(
                                padding: const EdgeInsets.only(bottom: 15.0),
                                child: Row(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Icon(Icons.check_circle, color: Color(0xFFD32F2F), size: 20),
                                    const SizedBox(width: 10),
                                    Expanded(
                                      child: Column(
                                        crossAxisAlignment: CrossAxisAlignment.start,
                                        children: [
                                          Text(evento['etapa'].toString().replaceAll('_', ' '), style: const TextStyle(fontWeight: FontWeight.bold, fontSize: 14)),
                                          Text(evento['descripcion'], style: const TextStyle(fontSize: 13, color: Colors.grey)),
                                          Text(DateFormat('dd/MM/yyyy - hh:mm a').format(fechaEv), style: const TextStyle(fontSize: 11, color: Colors.black45)),
                                        ],
                                      ),
                                    ),
                                  ],
                                ),
                              );
                            }).toList(),
                          ],
                        ),
                      ),
                    );
                  },
                ),
    );
  }
}