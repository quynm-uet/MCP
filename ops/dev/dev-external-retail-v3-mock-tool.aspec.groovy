DSL_VERSION = 3

import katalka.dsl.azure.Application
import katalka.dsl.azure.TlsCertificateCertManager
import katalka.dsl.azure.SharedEmptyDirVolume

specStorage << [
    subscription: 'dev-tlk',
    kubernetes_context: 'dev-tlk-cluster',
    namespace: 'dev-external-retail-v3-mock-tool',
    registry: 'tlktestregistry.azurecr.io',  // Using dev/test registry
    base_host: 'external-retail-v3-mock-tool.toloka-test.network',
    secret_prefix: 'dev-tlk',
    dns_zone: 'toloka-test.network'
]

setupNamespace {
    name = specStorage['namespace']
    subscription = specStorage['subscription']
    kubernetesContext = specStorage['kubernetes_context']

    enableServiceMesh = true

    addApplication 'external-retail-v3-test-mock-tool', {

        setupDeployment  {
            replicas = 1
        }

        setupNetwork {
            dnsZone = specStorage['dns_zone']
        }

        addContainer 'ms', {
            image = "${specStorage['registry']}/external-retail-server-v3-mock-tool"
            tag = 'main-+'

            cpu = 0.2
            ram = '500Mi'
            cpu_no_limit = true

            addEnv([
                USE_MLHUB_DATA_PATCH_GENERATOR: '1'
            ])

            addRoute("${specStorage['base_host']}-api-external-retail-v3-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-retail-v3')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-internal-retail-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/internal-retail-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-consulting-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/consulting-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-auto-insurance-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-auto-insurance-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-food-store-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-food-store-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-neobank-support-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-neobank-support-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-sandbox-telecom-support-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/sandbox-telecom-support-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-external-booking-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/external-booking-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-orch-consulting-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/orch-consulting-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-orch-corporate-bank-v1-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/orch-corporate-bank-v1')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-mcp-servers-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/mcp-servers')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addRoute("${specStorage['base_host']}-api-agentic-rlgym-test-mock-tool", {
                host = specStorage['base_host']
                addPaths('/v1/agentic-rlgym')
                targetPort = 8080
                connectTimeout = '1'
                readTimeout = '300'
                writeTimeout = '300'
            })

            addVolume(SharedEmptyDirVolume, '/var/log/tqms') {

                name = 'var-log'
                size = '1Gi'
            }

            addSecret 'JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-jwt-secret-key"  // Using existing dev jwt secret
            }
            addSecret 'ANTHROPIC_API_KEY', {
                name = "${specStorage['secret_prefix']}-anthropic-key"  // Using existing dev anthropic key
            }
            addSecret 'MLHUB_JWT_SECRET_KEY', {
                name = "${specStorage['secret_prefix']}-datagents-mlhub-jwt-secret"  // MLHub API key for data generation
            }
        }
    }
}

