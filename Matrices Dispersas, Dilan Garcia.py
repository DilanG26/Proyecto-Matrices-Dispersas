from typing import List, Tuple
import copy

# ===========================================================
#                   FUNCIONES AUXILIARES
# ===========================================================
def dimensiones(matriz: List[List[int]]) -> Tuple[int,int]:
    if not matriz:
        return 0, 0
    return len(matriz), len(matriz[0])

# ===========================================================
#                     CLASE COO
# ===========================================================
class COO:
    def __init__(self, filas=None, columnas=None, valores=None, forma=(0, 0)):
        self.filas = filas or []
        self.columnas = columnas or []
        self.valores = valores or []
        self.n_filas, self.n_columnas = forma

    @classmethod
    def desde_densa(cls, matriz: List[List[int]]):
        n, m = dimensiones(matriz)
        filas, columnas, valores = [], [], []
        for i in range(n):
            for j in range(m):
                valor = matriz[i][j]
                if valor != 0:
                    filas.append(i)
                    columnas.append(j)
                    valores.append(valor)
        return cls(filas, columnas, valores, (n, m))

    def a_densa(self):
        matriz = [[0] * self.n_columnas for _ in range(self.n_filas)]
        for f, c, v in zip(self.filas, self.columnas, self.valores):
            matriz[f][c] = v
        return matriz

    def a_coo(self):
        return copy.deepcopy(self)

    # ================= SUMA DE MATRICES =====================
    def sumar(self, otra):
        if (self.n_filas != otra.n_filas) or (self.n_columnas != otra.n_columnas):
            raise ValueError("Las matrices no tienen las mismas dimensiones.")

        resultado = {}

        for f, c, v in zip(self.filas, self.columnas, self.valores):
            resultado[(f, c)] = resultado.get((f, c), 0) + v

        for f, c, v in zip(otra.filas, otra.columnas, otra.valores):
            resultado[(f, c)] = resultado.get((f, c), 0) + v

        filas, columnas, valores = [], [], []
        for (f, c), v in resultado.items():
            if v != 0:
                filas.append(f)
                columnas.append(c)
                valores.append(v)

        return COO(filas, columnas, valores, (self.n_filas, self.n_columnas))

    # ================= OBTENER ELEMENTO =====================
    def obtener(self, f, c):
        for ff, cc, v in zip(self.filas, self.columnas, self.valores):
            if ff == f and cc == c:
                return v
        return 0

    # ================= CAMBIAR ELEMENTO =====================
    def asignar(self, f, c, v):
        for i in range(len(self.filas)):
            if self.filas[i] == f and self.columnas[i] == c:
                if v == 0:
                    self.filas.pop(i)
                    self.columnas.pop(i)
                    self.valores.pop(i)
                else:
                    self.valores[i] = v
                return

        if v != 0:
            self.filas.append(f)
            self.columnas.append(c)
            self.valores.append(v)

    # ================== OBTENER FILA ========================
    def obtener_fila(self, f):
        fila = [0] * self.n_columnas
        for ff, cc, v in zip(self.filas, self.columnas, self.valores):
            if ff == f:
                fila[cc] = v
        return fila

    # ================= OBTENER COLUMNA ======================
    def obtener_columna(self, c):
        columna = [0] * self.n_filas
        for ff, cc, v in zip(self.filas, self.columnas, self.valores):
            if cc == c:
                columna[ff] = v
        return columna

    # ================= TRANSPUESTA ==========================
    def transpuesta(self):
        return COO(self.columnas, self.filas, self.valores, (self.n_columnas, self.n_filas))

    # Conversión a CSR
    def a_csr(self):
        coo_ordenado = sorted(zip(self.filas, self.columnas, self.valores))
        filas = [f for f,_,_ in coo_ordenado]
        columnas = [c for _,c,_ in coo_ordenado]
        valores = [v for _,_,v in coo_ordenado]

        contador = [0] * (self.n_filas + 1)
        idx = 0
        for f in range(self.n_filas):
            while idx < len(filas) and filas[idx] == f:
                idx += 1
            contador[f+1] = idx
        return CSR(valores, columnas, contador, (self.n_filas, self.n_columnas))

    # Conversión a CSC
    def a_csc(self):
        trans = self.transpuesta()
        csr_trans = trans.a_csr()
        return CSC(csr_trans.valores, csr_trans.columnas, csr_trans.contador_filas, (self.n_filas, self.n_columnas))


# ===========================================================
#                     CLASE CSR
# ===========================================================
class CSR:
    def __init__(self, valores=None, columnas=None, contador_filas=None, forma=(0, 0)):
        self.valores = valores or []
        self.columnas = columnas or []
        self.contador_filas = contador_filas or [0] * (forma[0] + 1)
        self.n_filas, self.n_columnas = forma

    @classmethod
    def desde_densa(cls, matriz):
        n, m = dimensiones(matriz)
        valores, columnas, contador = [], [], [0]
        for i in range(n):
            count = 0
            for j in range(m):
                if matriz[i][j] != 0:
                    valores.append(matriz[i][j])
                    columnas.append(j)
                    count += 1
            contador.append(contador[-1] + count)
        return cls(valores, columnas, contador, (n, m))

    def a_densa(self):
        matriz = [[0]*self.n_columnas for _ in range(self.n_filas)]
        for f in range(self.n_filas):
            inicio = self.contador_filas[f]
            fin = self.contador_filas[f+1]
            for k in range(inicio, fin):
                matriz[f][self.columnas[k]] = self.valores[k]
        return matriz

    def a_coo(self):
        filas, columnas, valores = [], [], []
        for f in range(self.n_filas):
            inicio = self.contador_filas[f]
            fin = self.contador_filas[f+1]
            for k in range(inicio, fin):
                filas.append(f)
                columnas.append(self.columnas[k])
                valores.append(self.valores[k])
        return COO(filas, columnas, valores, (self.n_filas, self.n_columnas))

    def transpuesta(self):
        return self.a_coo().transpuesta().a_csr()


# ===========================================================
#                     CLASE CSC
# ===========================================================
class CSC:
    def __init__(self, valores=None, filas=None, contador_columnas=None, forma=(0, 0)):
        self.valores = valores or []
        self.filas = filas or []
        self.contador_columnas = contador_columnas or [0] * (forma[1] + 1)
        self.n_filas, self.n_columnas = forma

    @classmethod
    def desde_densa(cls, matriz):
        n, m = dimensiones(matriz)
        valores, filas, contador = [], [], [0]
        for j in range(m):
            count = 0
            for i in range(n):
                if matriz[i][j] != 0:
                    valores.append(matriz[i][j])
                    filas.append(i)
                    count += 1
            contador.append(contador[-1] + count)
        return cls(valores, filas, contador, (n, m))

    def a_densa(self):
        matriz = [[0]*self.n_columnas for _ in range(self.n_filas)]
        for j in range(self.n_columnas):
            inicio = self.contador_columnas[j]
            fin = self.contador_columnas[j+1]
            for k in range(inicio, fin):
                matriz[self.filas[k]][j] = self.valores[k]
        return matriz

    def a_coo(self):
        filas, columnas, valores = [], [], []
        for j in range(self.n_columnas):
            inicio = self.contador_columnas[j]
            fin = self.contador_columnas[j+1]
            for k in range(inicio, fin):
                filas.append(self.filas[k])
                columnas.append(j)
                valores.append(self.valores[k])
        return COO(filas, columnas, valores, (self.n_filas, self.n_columnas))


# ===========================================================
#               FUNCIONES PARA INGRESO DE MATRICES
# ===========================================================
def pedir_matriz_normal():
    print("\nEjemplo:")
    print("3 0 0\n0 5 0\n2 0 4\n")

    while True:
        try:
            n = int(input("Número de filas: "))
            m = int(input("Número de columnas: "))

            matriz = []
            for i in range(n):
                fila = list(map(int, input(f"Fila {i+1}: ").split()))
                if len(fila) != m:
                    print("❌ Error: cantidad incorrecta de columnas. Intente de nuevo.\n")
                    break
                matriz.append(fila)

            if len(matriz) == n:
                return matriz

        except:
            print("❌ Error: solo números enteros.\n")


def pedir_matriz_coo():
    n = int(input("Filas totales: "))
    m = int(input("Columnas totales: "))
    k = int(input("Cantidad de elementos no cero: "))

    filas, columnas, valores = [], [], []

    for i in range(k):
        filas.append(int(input(f"Fila {i+1}: ")))
        columnas.append(int(input(f"Columna {i+1}: ")))
        valores.append(int(input(f"Valor {i+1}: ")))

    return COO(filas, columnas, valores, (n, m))


def pedir_matriz_csr():
    n = int(input("Filas: "))
    m = int(input("Columnas: "))
    k = int(input("Cantidad de valores no cero: "))

    valores, columnas = [], []

    for i in range(k):
        valores.append(int(input(f"Valor {i+1}: ")))
        columnas.append(int(input(f"Columna {i+1}: ")))

    contador = []
    for i in range(n+1):
        contador.append(int(input(f"Contador[{i}]: ")))

    return CSR(valores, columnas, contador, (n, m))


def pedir_matriz_csc():
    n = int(input("Filas: "))
    m = int(input("Columnas: "))
    k = int(input("Cantidad de valores no cero: "))

    valores, filas = [], []

    for i in range(k):
        valores.append(int(input(f"Valor {i+1}: ")))
        filas.append(int(input(f"Fila {i+1}: ")))

    contador = []
    for i in range(m+1):
        contador.append(int(input(f"Contador[{i}]: ")))

    return CSC(valores, filas, contador, (n, m))


# ===========================================================
#                   SEGUNDO MENÚ
# ===========================================================
def menu_operaciones(matriz_obj):

    print("\n=== MENU DE OPERACIONES ===")
    print("1. SUMA DE MATRICES")
    print("2. OBTENER ELEMENTO")
    print("3. CAMBIAR ELEMENTO")
    print("4. MATRIZ TRANSPUESTA")
    print("5. OBTENER FILA")
    print("6. OBTENER COLUMNA")

    op = input("\nSeleccione una opción: ")

    coo = matriz_obj.a_coo()

    # =====================================================
    #                    SUMAR
    # =====================================================
    if op == "1":
        print("\n--- SUMA DE MATRICES ---")

        while True:
            nueva = pedir_matriz_normal()
            coo_n = COO.desde_densa(nueva)

            if (coo_n.n_filas, coo_n.n_columnas) != (coo.n_filas, coo.n_columnas):
                print("❌ Dimensiones no coinciden. Intente nuevamente.\n")
            else:
                resultado = coo.sumar(coo_n)
                print("\n=== RESULTADO ===")
                for fila in resultado.a_densa():
                    print(fila)
                break

    # =====================================================
    #              OBTENER ELEMENTO
    # =====================================================
    elif op == "2":
        f = int(input("Fila: "))
        c = int(input("Columna: "))
        print("Valor =", coo.obtener(f, c))

    # =====================================================
    #               CAMBIAR ELEMENTO
    # =====================================================
    elif op == "3":
        f = int(input("Fila: "))
        c = int(input("Columna: "))
        v = int(input("Nuevo valor: "))
        coo.asignar(f, c, v)

        print("\nMatriz actualizada:")
        for fila in coo.a_densa():
            print(fila)

    # =====================================================
    #              MATRIZ TRANSPUESTA
    # =====================================================
    elif op == "4":
        print("\nMatriz Transpuesta:")
        t = coo.transpuesta()
        for fila in t.a_densa():
            print(fila)

    # =====================================================
    #                  OBTENER FILA
    # =====================================================
    elif op == "5":
        f = int(input("Fila a obtener: "))
        print("Fila =", coo.obtener_fila(f))

    # =====================================================
    #                  OBTENER COLUMNA
    # =====================================================
    elif op == "6":
        c = int(input("Columna a obtener: "))
        print("Columna =", coo.obtener_columna(c))

    else:
        print("❌ Opción inválida.")


# ===========================================================
#                   MENÚ PRINCIPAL
# ===========================================================
def main():

    print("\n📘 Ejemplo de matriz que puedes ingresar:")
    print("3 0 0\n0 5 0\n2 0 4\n")

    print("1. AGREGAR MATRIZ NORMAL")
    print("2. AGREGAR MATRIZ COO")
    print("3. AGREGAR MATRIZ CSR")
    print("4. AGREGAR MATRIZ CSC")

    opcion = input("\nSeleccione una opción: ")

    # Opción 1
    if opcion == "1":
        matriz = pedir_matriz_normal()
        matriz_obj = COO.desde_densa(matriz)

    # Opción 2
    elif opcion == "2":
        matriz_obj = pedir_matriz_coo()

    # Opción 3
    elif opcion == "3":
        matriz_obj = pedir_matriz_csr()

    # Opción 4
    elif opcion == "4":
        matriz_obj = pedir_matriz_csc()

    else:
        print("Opción inválida.")
        return

    # Mostrar en matriz normal
    print("\n=== MATRIZ NORMAL ===")
    for fila in matriz_obj.a_coo().a_densa():
        print(fila)

    # COO
    coo = matriz_obj.a_coo()
    print("\n=== COO ===")
    print("Filas:", coo.filas)
    print("Columnas:", coo.columnas)
    print("Valores:", coo.valores)

    # CSR
    csr = coo.a_csr()
    print("\n=== CSR ===")
    print("Valores:", csr.valores)
    print("Columnas:", csr.columnas)
    print("Contador:", csr.contador_filas)

    # CSC
    csc = coo.a_csc()
    print("\n=== CSC ===")
    print("Valores:", csc.valores)
    print("Filas:", csc.filas)
    print("Contador:", csc.contador_columnas)

    # Menú secundario
    menu_operaciones(matriz_obj)


if __name__ == "__main__":
    main()
