       IDENTIFICATION DIVISION.
       PROGRAM-ID. FIG1.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-A    PIC X(5)  VALUE SPACES.
       01 WS-B    PIC X(3)  VALUE ZEROS.
       01 WS-C    PIC 9(3)  VALUE ZEROS.
       01 WS-D    PIC 9(11) VALUE 12345678901.
       01 WS-E    PIC X(2)  VALUE LOW-VALUES.
       01 WS-F    PIC X(2)  VALUE HIGH-VALUES.
       PROCEDURE DIVISION.
      *> cobol-lint CL002 main-para
       MAIN-PARA.
           DISPLAY "A=[" WS-A "]".
           DISPLAY "B=[" WS-B "]".
           DISPLAY "C=[" WS-C "]".
           DISPLAY "D=[" WS-D "]".
           STOP RUN.