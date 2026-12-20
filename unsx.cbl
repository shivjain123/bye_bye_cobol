       IDENTIFICATION DIVISION.
       PROGRAM-ID. UNSX.
       DATA DIVISION.
       WORKING-STORAGE SECTION.
       01 WS-LINE PIC X(13) VALUE 'AA,BBB,C,DDDD'.
       01 WS-R1 PIC X(5).
       01 WS-R2 PIC X(5).
       01 WS-R3 PIC X(5).
       01 WS-C1 PIC 99.
       01 WS-C2 PIC 99.
       01 WS-PTR PIC 99 VALUE 1.
       01 WS-T PIC 99 VALUE 0.
       PROCEDURE DIVISION.
       MAIN-PARA.
           MOVE 1 TO WS-PTR
           MOVE 0 TO WS-T
           UNSTRING WS-LINE DELIMITED BY ','
               INTO WS-R1 COUNT IN WS-C1
                    WS-R2 COUNT IN WS-C2
               WITH POINTER WS-PTR
               TALLYING IN WS-T
               ON OVERFLOW
                   DISPLAY 'U1 OVERFLOW'
               NOT ON OVERFLOW
                   DISPLAY 'U1 OK'
           END-UNSTRING
           DISPLAY 'U1 [' WS-R1 '][' WS-R2 '] ' WS-C1 ' ' WS-C2
               ' PTR ' WS-PTR ' T ' WS-T
           UNSTRING WS-LINE DELIMITED BY ','
               INTO WS-R1 WS-R2 WS-R3
               WITH POINTER WS-PTR
               ON OVERFLOW
                   DISPLAY 'U2 OVERFLOW'
               NOT ON OVERFLOW
                   DISPLAY 'U2 OK'
           END-UNSTRING
           DISPLAY 'U2 [' WS-R1 '][' WS-R2 '][' WS-R3 '] PTR ' WS-PTR
           UNSTRING WS-LINE DELIMITED BY ','
               INTO WS-R1
               WITH POINTER WS-PTR
               ON OVERFLOW
                   DISPLAY 'U3 BAD POINTER'
           END-UNSTRING
           DISPLAY 'U3 [' WS-R1 '] PTR ' WS-PTR
           MOVE 5 TO WS-T
           UNSTRING WS-LINE DELIMITED BY ','
               INTO WS-R1 WS-R2 WS-R3 TALLYING IN WS-T
           DISPLAY 'U4 [' WS-R1 '][' WS-R2 '][' WS-R3 '] T ' WS-T
           STOP RUN.
